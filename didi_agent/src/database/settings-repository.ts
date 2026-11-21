import Database from 'better-sqlite3';

export interface ISettingsRepository {
  get(key: string): string | null;
  set(key: string, value: string): void;
  setMany(entries: Record<string, string>): void;
  all(): Record<string, string>;
  has(key: string): boolean;
}

export class InMemorySettingsRepository implements ISettingsRepository {
  private store = new Map<string, string>();

  get(key: string): string | null {
    return this.store.has(key) ? (this.store.get(key) as string) : null;
  }

  set(key: string, value: string): void {
    this.store.set(key, value);
  }

  setMany(entries: Record<string, string>): void {
    for (const [k, v] of Object.entries(entries)) {
      this.store.set(k, v);
    }
  }

  all(): Record<string, string> {
    const result: Record<string, string> = {};
    for (const [k, v] of this.store.entries()) {
      result[k] = v;
    }
    return result;
  }

  has(key: string): boolean {
    return this.store.has(key);
  }
}

export class SqliteSettingsRepository implements ISettingsRepository {
  private readonly db: InstanceType<typeof Database>;

  constructor(dbPath: string) {
    this.db = new Database(dbPath);
    this.db.exec(
      'CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL, updated_at DATETIME DEFAULT CURRENT_TIMESTAMP)'
    );
  }

  // Allow injection for tests
  static fromDatabase(db: InstanceType<typeof Database>): SqliteSettingsRepository {
    const instance = Object.create(SqliteSettingsRepository.prototype) as SqliteSettingsRepository;
    (instance as unknown as { db: InstanceType<typeof Database> }).db = db;
    db.exec('CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL, updated_at DATETIME DEFAULT CURRENT_TIMESTAMP)');
    return instance;
  }

  get(key: string): string | null {
    const row = this.db.prepare('SELECT value FROM settings WHERE key = ?').get(key) as { value: string } | undefined;
    return row ? row.value : null;
  }

  set(key: string, value: string): void {
    this.db
      .prepare(
        'INSERT INTO settings (key, value, updated_at) VALUES (?, ?, CURRENT_TIMESTAMP) ON CONFLICT(key) DO UPDATE SET value = excluded.value, updated_at = CURRENT_TIMESTAMP'
      )
      .run(key, value);
  }

  setMany(entries: Record<string, string>): void {
    const stmt = this.db.prepare(
      'INSERT INTO settings (key, value, updated_at) VALUES (?, ?, CURRENT_TIMESTAMP) ON CONFLICT(key) DO UPDATE SET value = excluded.value, updated_at = CURRENT_TIMESTAMP'
    );
    const tx = this.db.transaction((items: [string, string][]) => {
      for (const [k, v] of items) {
        stmt.run(k, v);
      }
    });
    tx(Object.entries(entries));
  }

  all(): Record<string, string> {
    const rows = this.db.prepare('SELECT key, value FROM settings').all() as Array<{ key: string; value: string }>;
    const result: Record<string, string> = {};
    for (const row of rows) {
      result[row.key] = row.value;
    }
    return result;
  }

  has(key: string): boolean {
    const row = this.db.prepare('SELECT 1 FROM settings WHERE key = ?').get(key);
    return !!row;
  }

  close(): void {
    this.db.close();
  }
}
