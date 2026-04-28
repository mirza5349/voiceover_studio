export type GenerateMode = 'single' | 'multiple';

export type AudioFormat = 'mp3' | 'wav';

export interface Audio {
  id: string;
  title: string;
  voice: string;
  voiceLabel: string;
  language: string;
  speakingStyle: string;
  speed: number;
  pitch: number;
  volume: number;
  duration: number;
  format: string;
  quality: string;
  audioUrl: string;
  fileName: string;
  fileSize: number;
  waveform: number[];
  createdAt: string;
  updatedAt: string;
}

export interface VoiceOption {
  id: string;
  name: string;
  label: string;
  gender: string;
  language: string;
  languageLabel: string;
  provider: string;
  type: string;
  styles: string[];
  sampleText: string;
}

export interface VoicesResponse {
  voices: VoiceOption[];
  languages: { code: string; label: string }[];
  speakingStyles: string[];
}

export interface StorageInfo {
  usedBytes: number;
  quotaBytes: number;
}

export interface GenerateRequest {
  text: string;
  mode: GenerateMode;
  language: string;
  voice: string;
  speakingStyle: string;
  speed: number;
  pitch: number;
  volume: number;
  format: AudioFormat;
  quality: string;
  addPauseBetweenParagraphs: boolean;
  title?: string;
}

export type SortOption = 'newest' | 'oldest' | 'title';
export type ListView = 'list' | 'grid';
