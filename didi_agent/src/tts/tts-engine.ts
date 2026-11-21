export interface ITtsEngine {
  setVoice(voiceId: string): void;
  getVoice(): string | null;
}

export class TtsEngine implements ITtsEngine {
  private voice: string | null = null;

  setVoice(voiceId: string): void {
    this.voice = voiceId;
  }

  getVoice(): string | null {
    return this.voice;
  }
}
