<script setup lang="ts">
import { useProfilesStore } from '@/stores/profiles'
import ProfileSidebar from '@/components/ProfileSidebar.vue'
import TTSForm from '@/components/TTSForm.vue'

const store = useProfilesStore()
</script>

<template>
  <div class="layout">
    <ProfileSidebar />
    <main class="main">
      <TTSForm v-if="store.selectedProfile" />
      <div v-else class="empty-state">
        <p>Select a voice profile from the sidebar to get started.</p>
      </div>
    </main>
  </div>
</template>

<style scoped>
.layout {
  display: flex;
  min-height: 100vh;
}
.main {
  flex: 1;
  display: flex;
  align-items: flex-start;
  justify-content: center;
  padding: 3rem 2rem;
  background: #181825;
}
.empty-state {
  color: #6c7086;
  font-size: 1rem;
  margin-top: 8rem;
  text-align: center;
}
</style>
