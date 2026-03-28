import { defineStore } from 'pinia'
import { ref } from 'vue'
import client from '@/api/client'
import type { VoiceProfile } from '@/types'

export const useProfilesStore = defineStore('profiles', () => {
  const profiles = ref<VoiceProfile[]>([])
  const selectedProfile = ref<VoiceProfile | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)

  async function fetchProfiles() {
    loading.value = true
    error.value = null
    try {
      const { data } = await client.get<VoiceProfile[]>('/profiles/')
      profiles.value = data
    } catch (e: any) {
      error.value = e.message ?? 'Failed to load profiles'
    } finally {
      loading.value = false
    }
  }

  function selectProfile(profile: VoiceProfile) {
    selectedProfile.value = profile
  }

  async function uploadProfile(name: string, file: File): Promise<VoiceProfile> {
    const form = new FormData()
    form.append('name', name)
    form.append('file', file)
    const { data } = await client.post<VoiceProfile>('/profiles/', form, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    profiles.value.push(data)
    return data
  }

  async function removeProfile(id: string) {
    await client.delete(`/profiles/${id}`)
    profiles.value = profiles.value.filter((p: VoiceProfile) => p.id !== id)
    if (selectedProfile.value?.id === id) {
      selectedProfile.value = null
    }
  }

  return { profiles, selectedProfile, loading, error, fetchProfiles, selectProfile, uploadProfile, removeProfile }
})
