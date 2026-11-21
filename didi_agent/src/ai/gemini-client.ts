export interface IGeminiClient {
  setApiKey(apiKey: string): void;
  isConfigured(): boolean;
}

export class GeminiClient implements IGeminiClient {
  private apiKey: string | null = null;

  setApiKey(apiKey: string): void {
    this.apiKey = apiKey;
  }

  isConfigured(): boolean {
    return !!this.apiKey && this.apiKey.length > 0;
  }

  getApiKey(): string | null {
    return this.apiKey;
  }
}
