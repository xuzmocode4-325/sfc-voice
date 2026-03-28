export interface VoiceProfile {
  id: string
  name: string
  file_path: string
  created_at: string
}

export interface TTSRequest {
  text: string
  profile_id: string
}
