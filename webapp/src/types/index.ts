export interface ThoughtRecord {
  record_id: string;
  situation: string;
  automatic_thought: string;
  emotion: EmotionType;
  emotion_intensity: number;
  cognitive_distortions: CognitiveDistortion[];
  alternative_thought?: string;
  outcome_emotion_intensity?: number;
  timestamp: string;
}

export interface ThoughtProcessRequest {
  situation: string;
  thought: string;
  emotion: EmotionType;
  emotion_intensity: number;
  urge_intensity?: number;
}

export interface ThoughtResponse {
  success: boolean;
  response: string;
  analysis: ThoughtAnalysis;
  thought_record_id: string;
  next_steps: string[];
}

export interface ThoughtAnalysis {
  detected_distortions: CognitiveDistortionDetection[];
  emotions_detected: Record<string, number>;
  urgency_level: 'low' | 'medium' | 'high';
  language: 'ar' | 'en';
}

export interface CognitiveDistortionDetection {
  type: CognitiveDistortion;
  confidence: number;
  matched_terms: string[];
}

export type EmotionType =
  | 'anxiety'
  | 'shame'
  | 'guilt'
  | 'arousal'
  | 'sadness'
  | 'anger'
  | 'hope'
  | 'peace';

export type CognitiveDistortion =
  | 'objectification'
  | 'catastrophizing'
  | 'all_or_nothing'
  | 'mind_reading'
  | 'emotional_reasoning'
  | 'should_statements'
  | 'labeling';

export interface UrgeLog {
  log_id: string;
  urge_intensity: number;
  trigger_type: TriggerType;
  trigger_description?: string;
  coping_strategy?: string;
  outcome?: 'surfed' | 'redirected' | 'relapsed';
  duration_minutes?: number;
  timestamp: string;
}

export interface UrgeHandleRequest {
  urge_intensity: number;
  trigger_type: TriggerType;
  trigger_description?: string;
}

export interface UrgeResponse {
  success: boolean;
  response: string;
  is_crisis: boolean;
  urge_log_id: string;
  suggested_actions: ImmediateAction[];
  timer_duration: number;
}

export interface ImmediateAction {
  category: 'physical' | 'mental' | 'environmental' | 'urgent';
  action: string;
  duration: string;
}

export type TriggerType =
  | 'stress'
  | 'boredom'
  | 'loneliness'
  | 'social_media'
  | 'visual'
  | 'sleep_deprivation'
  | 'other';

export interface ProgressData {
  current_streak: number;
  total_urges: number;
  urges_surfed: number;
  urge_surf_success_rate: number;
  thought_records_completed: number;
  average_emotion_improvement: number;
  most_common_distortion?: CognitiveDistortion;
  most_common_trigger?: TriggerType;
}

export interface ApiResponse<T> {
  data?: T;
  error?: string;
  status: number;
}
