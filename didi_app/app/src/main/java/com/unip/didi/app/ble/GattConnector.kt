package com.unip.didi.app.ble

import android.annotation.SuppressLint
import android.bluetooth.BluetoothDevice
import android.bluetooth.BluetoothGatt
import android.bluetooth.BluetoothGattCallback
import android.bluetooth.BluetoothGattCharacteristic
import android.bluetooth.BluetoothGattDescriptor
import android.bluetooth.BluetoothManager
import android.bluetooth.BluetoothProfile
import android.content.Context
import android.os.Handler
import android.os.Looper
import java.util.UUID

class GattConnector(
    context: Context,
    private val onWriteInterrupted: () -> Unit = {}
) {
    private val appContext = context.applicationContext
    private val handler = Handler(Looper.getMainLooper())
    private var gatt: BluetoothGatt? = null
    private var timeout: Runnable? = null
    private var onReady: (() -> Unit)? = null
    private var onFailure: ((String) -> Unit)? = null
    private var readResult: ((String) -> Unit)? = null
    private var readFailure: ((String) -> Unit)? = null
    private var readTimeout: Runnable? = null
    private var pendingPayload: ByteArray? = null
    private var saveResponse: ((String) -> Unit)? = null
    private var saveFailure: ((String) -> Unit)? = null
    private var saveTimeout: Runnable? = null

    @SuppressLint("MissingPermission")
    fun connect(address: String, onReady: () -> Unit, onFailure: (String) -> Unit) {
        close()
        this.onReady = onReady
        this.onFailure = onFailure

        val manager = appContext.getSystemService(Context.BLUETOOTH_SERVICE) as? BluetoothManager
        val device = manager?.adapter?.getRemoteDevice(address)
        if (device == null) {
            fail("Bluetooth indisponivel")
            return
        }

        val task = Runnable { fail("Tempo esgotado ao conectar") }
        timeout = task
        handler.postDelayed(task, GattValidator.CONNECT_TIMEOUT_MS)
        gatt = device.connectGatt(appContext, false, callback, BluetoothDevice.TRANSPORT_LE)
    }

    fun readSettings(onResult: (String, String) -> Unit, onError: (String) -> Unit) {
        readCharacteristic(BleUuids.SETTINGS_CHARACTERISTIC_UUID, onError) { stateJson ->
            readCharacteristic(BleUuids.HARDWARE_CHARACTERISTIC_UUID, onError) { hardwareJson ->
                onResult(stateJson, hardwareJson)
            }
        }
    }

    @SuppressLint("MissingPermission")
    private fun readCharacteristic(uuid: String, onError: (String) -> Unit, onResult: (String) -> Unit) {
        val currentGatt = gatt
        val characteristic = characteristicFor(uuid)
        if (currentGatt == null || characteristic == null) {
            onError("Conexao BLE indisponivel")
            return
        }

        readResult = onResult
        readFailure = onError
        val task = Runnable { failRead("Tempo esgotado ao ler configuracoes") }
        readTimeout = task
        handler.postDelayed(task, GattValidator.READ_TIMEOUT_MS)
        if (!currentGatt.readCharacteristic(characteristic)) {
            failRead("Falha ao ler configuracoes")
        }
    }

    @SuppressLint("MissingPermission")
    fun writeSettings(payload: ByteArray, onResponse: (String) -> Unit, onError: (String) -> Unit) {
        val currentGatt = gatt
        val characteristic = settingsCharacteristic()
        if (currentGatt == null || characteristic == null) {
            onError("Conexao BLE indisponivel")
            return
        }

        saveResponse = onResponse
        saveFailure = onError
        pendingPayload = payload
        val task = Runnable { failSave("Tempo esgotado ao salvar configuracoes") }
        saveTimeout = task
        handler.postDelayed(task, GattValidator.SAVE_TIMEOUT_MS)

        currentGatt.setCharacteristicNotification(characteristic, true)
        val descriptor = characteristic.getDescriptor(UUID.fromString(BleUuids.CLIENT_CONFIG_DESCRIPTOR_UUID))
        if (descriptor == null) {
            failSave("Notificacao de confirmacao indisponivel")
            return
        }
        descriptor.value = BluetoothGattDescriptor.ENABLE_NOTIFICATION_VALUE
        if (!currentGatt.writeDescriptor(descriptor)) {
            failSave("Falha ao ativar confirmacao do assistente")
        }
    }

    @SuppressLint("MissingPermission")
    fun close() {
        cancelTimeout()
        cancelReadTimeout()
        cancelSaveTimeout()
        onReady = null
        onFailure = null
        readResult = null
        readFailure = null
        pendingPayload = null
        saveResponse = null
        saveFailure = null
        gatt?.disconnect()
        gatt?.close()
        gatt = null
    }

    private fun settingsCharacteristic(): BluetoothGattCharacteristic? =
        characteristicFor(BleUuids.SETTINGS_CHARACTERISTIC_UUID)

    private fun characteristicFor(uuid: String): BluetoothGattCharacteristic? {
        return gatt?.getService(UUID.fromString(BleUuids.SERVICE_UUID))
            ?.getCharacteristic(UUID.fromString(uuid))
    }

    private fun cancelTimeout() {
        timeout?.let { handler.removeCallbacks(it) }
        timeout = null
    }

    private fun cancelReadTimeout() {
        readTimeout?.let { handler.removeCallbacks(it) }
        readTimeout = null
    }

    private fun cancelSaveTimeout() {
        saveTimeout?.let { handler.removeCallbacks(it) }
        saveTimeout = null
    }

    private fun fail(message: String) {
        val failure = onFailure
        close()
        failure?.invoke(message)
    }

    private fun succeed() {
        val ready = onReady
        cancelTimeout()
        onReady = null
        onFailure = null
        ready?.invoke()
    }

    private fun failRead(message: String) {
        val failure = readFailure
        cancelReadTimeout()
        readResult = null
        readFailure = null
        failure?.invoke(message)
    }

    private fun succeedRead(payload: String) {
        val result = readResult
        cancelReadTimeout()
        readResult = null
        readFailure = null
        result?.invoke(payload)
    }

    private fun failSave(message: String) {
        val failure = saveFailure
        cancelSaveTimeout()
        pendingPayload = null
        saveResponse = null
        saveFailure = null
        failure?.invoke(message)
    }

    private fun interruptSave() {
        if (saveResponse == null && saveFailure == null) return
        cancelSaveTimeout()
        pendingPayload = null
        saveResponse = null
        saveFailure = null
        onWriteInterrupted()
    }

    private fun succeedSave(response: String) {
        val success = saveResponse
        cancelSaveTimeout()
        pendingPayload = null
        saveResponse = null
        saveFailure = null
        success?.invoke(response)
    }

    private val callback = object : BluetoothGattCallback() {
        @SuppressLint("MissingPermission")
        override fun onConnectionStateChange(gatt: BluetoothGatt, status: Int, newState: Int) {
            if (status != BluetoothGatt.GATT_SUCCESS) {
                handler.post { fail(GattValidator.failureMessage(status)) }
                return
            }
            when (newState) {
                BluetoothProfile.STATE_CONNECTED -> gatt.requestMtu(GattValidator.MTU)
                BluetoothProfile.STATE_DISCONNECTED -> handler.post {
                    interruptSave()
                    fail("Conexao encerrada")
                }
            }
        }

        @SuppressLint("MissingPermission")
        override fun onMtuChanged(gatt: BluetoothGatt, mtu: Int, status: Int) {
            gatt.discoverServices()
        }

        override fun onServicesDiscovered(gatt: BluetoothGatt, status: Int) {
            if (status != BluetoothGatt.GATT_SUCCESS) {
                handler.post { fail(GattValidator.failureMessage(status)) }
                return
            }
            val byService = gatt.services.associate { service ->
                service.uuid.toString() to service.characteristics.map { it.uuid.toString() }.toSet()
            }
            val error = GattValidator.validate(byService)
            handler.post {
                if (error != null) fail(error) else succeed()
            }
        }

        @Suppress("DEPRECATION")
        override fun onCharacteristicRead(
            gatt: BluetoothGatt,
            characteristic: BluetoothGattCharacteristic,
            status: Int
        ) {
            val bytes = characteristic.value ?: ByteArray(0)
            handler.post {
                if (status == BluetoothGatt.GATT_SUCCESS) {
                    succeedRead(String(bytes, Charsets.UTF_8))
                } else {
                    failRead("Falha ao ler configuracoes (codigo $status)")
                }
            }
        }

        @SuppressLint("MissingPermission")
        @Suppress("DEPRECATION")
        override fun onDescriptorWrite(gatt: BluetoothGatt, descriptor: BluetoothGattDescriptor, status: Int) {
            val payload = pendingPayload
            val characteristic = descriptor.characteristic
            handler.post {
                if (status != BluetoothGatt.GATT_SUCCESS || payload == null) {
                    failSave("Falha ao ativar confirmacao do assistente (codigo $status)")
                    return@post
                }
                characteristic.value = payload
                characteristic.writeType = BluetoothGattCharacteristic.WRITE_TYPE_DEFAULT
                if (!gatt.writeCharacteristic(characteristic)) {
                    failSave("Falha ao enviar configuracoes")
                }
            }
        }

        @Suppress("DEPRECATION")
        override fun onCharacteristicWrite(
            gatt: BluetoothGatt,
            characteristic: BluetoothGattCharacteristic,
            status: Int
        ) {
            handler.post {
                if (status != BluetoothGatt.GATT_SUCCESS) {
                    failSave("Falha ao enviar configuracoes (codigo $status)")
                }
            }
        }

        @Suppress("DEPRECATION")
        override fun onCharacteristicChanged(gatt: BluetoothGatt, characteristic: BluetoothGattCharacteristic) {
            val bytes = characteristic.value ?: ByteArray(0)
            handler.post { succeedSave(String(bytes, Charsets.UTF_8)) }
        }
    }
}
