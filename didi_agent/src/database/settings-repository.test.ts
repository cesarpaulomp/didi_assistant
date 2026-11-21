import { describe, it, expect } from 'vitest';
import { unlinkSync } from 'node:fs';
import Database from 'better-sqlite3';
import {
  InMemorySettingsRepository,
  SqliteSettingsRepository
} from './settings-repository.js';

describe('InMemorySettingsRepository', () => {
  it('get retorna null quando chave ausente', () => {
    const repo = new InMemorySettingsRepository();
    expect(repo.get('x')).toBeNull();
    expect(repo.has('x')).toBe(false);
    expect(repo.all()).toEqual({});
  });

  it('set e get funcionam', () => {
    const repo = new InMemorySettingsRepository();
    repo.set('a', '1');
    expect(repo.get('a')).toBe('1');
    expect(repo.has('a')).toBe(true);
  });

  it('setMany persiste várias', () => {
    const repo = new InMemorySettingsRepository();
    repo.setMany({ a: '1', b: '2' });
    expect(repo.all()).toEqual({ a: '1', b: '2' });
  });
});

describe('SqliteSettingsRepository', () => {
  it('cria tabela e persiste valores', () => {
    const db = new Database(':memory:');
    const repo = SqliteSettingsRepository.fromDatabase(db);
    repo.set('k', 'v');
    expect(repo.get('k')).toBe('v');
    expect(repo.has('k')).toBe(true);
    expect(repo.all()).toEqual({ k: 'v' });
  });

  it('setMany e get ausente', () => {
    const db = new Database(':memory:');
    const repo = SqliteSettingsRepository.fromDatabase(db);
    repo.setMany({ a: '1', b: '2' });
    expect(repo.get('zzz')).toBeNull();
    expect(repo.has('zzz')).toBe(false);
    expect(Object.keys(repo.all()).length).toBe(2);
  });

  it('constructor cria db em arquivo temporário', () => {
    const tmp = `${process.cwd()}/test-${Date.now()}.db`;
    const repo = new SqliteSettingsRepository(tmp);
    repo.set('x', 'y');
    expect(repo.get('x')).toBe('y');
    repo.close();
    try { unlinkSync(tmp); } catch { /* ignore */ }
  });

  it('close fecha conexão', () => {
    const db = new Database(':memory:');
    const repo = SqliteSettingsRepository.fromDatabase(db);
    repo.close();
    expect(() => repo.get('a')).toThrow();
  });
});
