<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useProfilesStore } from '@/stores/profiles'

const store = useProfilesStore()
const showUpload = ref(false)
const uploadName = ref('')
const uploadFile = ref<File | null>(null)
const uploading = ref(false)
const uploadError = ref<string | null>(null)

onMounted(() => store.fetchProfiles())

function onFileChange(e: Event) {
  const input = e.target as HTMLInputElement
  uploadFile.value = input.files?.[0] ?? null
}

async function submitUpload() {
  if (!uploadName.value.trim() || !uploadFile.value) return
  uploading.value = true
  uploadError.value = null
  try {
    await store.uploadProfile(uploadName.value.trim(), uploadFile.value)
    showUpload.value = false
    uploadName.value = ''
    uploadFile.value = null
  } catch (e: any) {
    uploadError.value = e.response?.data?.detail ?? 'Upload failed'
  } finally {
    uploading.value = false
  }
}
</script>

<template>
  <aside class="sidebar">
    <div class="sidebar-header">
      <h2>Voice Profiles</h2>
      <button class="btn-icon" title="Add profile" @click="showUpload = !showUpload">+</button>
    </div>

    <div v-if="showUpload" class="upload-form">
      <input v-model="uploadName" placeholder="Profile name" class="input" />
      <input type="file" accept=".wav" @change="onFileChange" class="input" />
      <p v-if="uploadError" class="error">{{ uploadError }}</p>
      <div class="upload-actions">
        <button class="btn" :disabled="uploading" @click="submitUpload">
          {{ uploading ? 'Uploading…' : 'Save' }}
        </button>
        <button class="btn btn-ghost" @click="showUpload = false">Cancel</button>
      </div>
    </div>

    <p v-if="store.loading" class="hint">Loading…</p>
    <p v-else-if="store.error" class="error">{{ store.error }}</p>
    <p v-else-if="store.profiles.length === 0" class="hint">No profiles yet.</p>

    <ul v-else class="profile-list">
      <li
        v-for="profile in store.profiles"
        :key="profile.id"
        class="profile-item"
        :class="{ active: store.selectedProfile?.id === profile.id }"
        @click="store.selectProfile(profile)"
      >
        <span>{{ profile.name }}</span>
        <button
          v-if="profile.name !== 'Default'"
          class="btn-delete"
          title="Delete"
          @click.stop="store.removeProfile(profile.id)"
        >✕</button>
      </li>
    </ul>

    <p v-if="!store.selectedProfile" class="hint select-hint">
      Select a voice profile to get started.
    </p>
  </aside>
</template>

<style scoped>
.sidebar {
  width: 260px;
  min-height: 100vh;
  background: #1e1e2e;
  padding: 1.5rem 1rem;
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  border-right: 1px solid #2d2d3f;
}
.sidebar-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.sidebar-header h2 {
  font-size: 1rem;
  font-weight: 600;
  color: #cdd6f4;
}
.btn-icon {
  background: none;
  border: 1px solid #45475a;
  color: #cdd6f4;
  border-radius: 4px;
  width: 28px;
  height: 28px;
  font-size: 1.2rem;
  cursor: pointer;
  line-height: 1;
}
.upload-form {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  background: #181825;
  padding: 0.75rem;
  border-radius: 6px;
}
.input {
  background: #313244;
  border: 1px solid #45475a;
  border-radius: 4px;
  padding: 0.4rem 0.6rem;
  color: #cdd6f4;
  font-size: 0.85rem;
  width: 100%;
  box-sizing: border-box;
}
.upload-actions {
  display: flex;
  gap: 0.5rem;
}
.btn {
  background: #89b4fa;
  color: #1e1e2e;
  border: none;
  border-radius: 4px;
  padding: 0.4rem 0.8rem;
  cursor: pointer;
  font-weight: 600;
  font-size: 0.85rem;
}
.btn:disabled { opacity: 0.6; cursor: default; }
.btn-ghost {
  background: transparent;
  border: 1px solid #45475a;
  color: #cdd6f4;
}
.profile-list {
  list-style: none;
  padding: 0;
  margin: 0;
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}
.profile-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0.5rem 0.75rem;
  border-radius: 6px;
  cursor: pointer;
  color: #bac2de;
  font-size: 0.9rem;
  transition: background 0.15s;
}
.profile-item:hover { background: #2d2d3f; }
.profile-item.active { background: #313244; color: #89b4fa; font-weight: 600; }
.btn-delete {
  background: none;
  border: none;
  color: #f38ba8;
  cursor: pointer;
  font-size: 0.75rem;
  padding: 0 4px;
  opacity: 0;
  transition: opacity 0.15s;
}
.profile-item:hover .btn-delete { opacity: 1; }
.hint { font-size: 0.8rem; color: #6c7086; padding: 0 0.25rem; }
.select-hint { margin-top: auto; text-align: center; }
.error { color: #f38ba8; font-size: 0.8rem; }
</style>
