<template>
  <v-app>
    <v-app-bar color="primary" density="comfortable" flat>
      <v-app-bar-title class="font-weight-medium">
        PulsePolls
      </v-app-bar-title>
      <v-spacer></v-spacer>
      <v-btn
        :to="{ name: 'public' }"
        variant="text"
        class="text-white"
        aria-label="View public polls"
      >
        Public Polls
      </v-btn>
      <v-btn
        :to="{ name: 'create' }"
        variant="text"
        class="text-white"
        aria-label="Create a poll"
      >
        Create Poll
      </v-btn>
    </v-app-bar>

    <v-main>
      <v-container class="py-8" fluid>
        <router-view></router-view>
      </v-container>
    </v-main>

    <v-footer app color="primary" class="text-white">
      <v-container class="py-2">
        <span>Built for lightweight polls — share responsibly.</span>
      </v-container>
    </v-footer>
  </v-app>
</template>

<script setup>
</script>

<style>
html, body, #app {
  height: 100%;
}
</style>
