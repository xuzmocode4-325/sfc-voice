<script setup lang="ts">
import { ref } from 'vue'
import { useProfilesStore } from '@/stores/profiles'
import client from '@/api/client'

const store = useProfilesStore()
const text = ref('')
const loading = ref(false)
const error = ref<string | null>(null)
const audioUrl = ref<string | null>(null)

async function generate() {
  if (!text.value.trim() || !store.selectedProfile) return
  loading.value = true
  error.value = null

  // Revoke previous blob URL to free memory
  if (audioUrl.value) {
    URL.revokeObjectURL(audioUrl.value)
    audioUrl.value = null
  }

  try {
    const response = await client.post(
      '/tts/generate',
      { text: text.value, profile_id: store.selectedProfile.id },
      { responseType: 'blob' },
    )
    const blob = new Blob([response.data], { type: 'audio/wav' })
    audioUrl.value = URL.createObjectURL(blob)
  } catch (e: any) {
    error.value = e.response?.data?.detail ?? 'Generation failed'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="tts-form">
    <h2>Generate Speech</h2>
    <p class="profile-badge">
      Profile: <strong>{{ store.selectedProfile?.name }}</strong>
    </p>

    <textarea
      v-model="text"
      class="textarea"
      placeholder="Enter text to convert to speech…"
      rows="5"
    />

    <button class="btn" :disabled="loading || !text.trim()" @click="generate">
      {{ loading ? 'Generating…' : 'Generate' }}
    </button>

    <p v-if="error" class="error">{{ error }}</p>

    <div v-if="audioUrl" class="audio-section">
      <audio :src="audioUrl" controls autoplay class="audio-player" />
      <a :href="audioUrl" download="output.wav" class="btn btn-ghost download-btn">
        Download
      </a>
    </div>
  </div>
</template>

<style scoped>
.tts-form {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  max-width: 640px;
  width: 100%;
}
h2 {
  font-size: 1.4rem;
  font-weight: 700;
  color: #cdd6f4;
}
.profile-badge {
  font-size: 0.9rem;
  color: #a6adc8;
}
.profile-badge strong { color: #89b4fa; }
.textarea {
  width: 100%;
  box-sizing: border-box;
  background: #1e1e2e;
  border: 1px solid #45475a;
  border-radius: 8px;
  padding: 0.75rem;
  color: #cdd6f4;
  font-size: 1rem;
  resize: vertical;
  font-family: inherit;
  outline: none;
}
.textarea:focus { border-color: #89b4fa; }
.btn {
  align-self: flex-start;
  background: #89b4fa;
  color: #1e1e2e;
  border: none;
  border-radius: 6px;
  padding: 0.6rem 1.4rem;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: opacity 0.15s;
}
.btn:disabled { opacity: 0.5; cursor: default; }
.btn-ghost {
  background: transparent;
  border: 1px solid #45475a;
  color: #cdd6f4;
  text-decoration: none;
  font-size: 0.9rem;
  padding: 0.4rem 1rem;
}
.audio-section {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}
.audio-player { width: 100%; }
.download-btn { align-self: flex-start; }
.error { color: #f38ba8; font-size: 0.9rem; }
</style>
