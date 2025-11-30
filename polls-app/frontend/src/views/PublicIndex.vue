<template>
  <v-row class="mb-6" align="center">
    <v-col cols="12" md="6">
      <h1 class="text-h4 font-weight-bold mb-2">Public Polls</h1>
      <p class="text-body-1">Discover top community polls or browse the latest additions.</p>
    </v-col>
    <v-col cols="12" md="6" class="d-flex align-center justify-end">
      <v-btn-toggle
        v-model="sortOrder"
        color="primary"
        mandatory
        class="sort-toggle"
        aria-label="Sort polls"
      >
        <v-btn value="latest">Latest</v-btn>
        <v-btn value="top">Top</v-btn>
      </v-btn-toggle>
    </v-col>
  </v-row>

  <v-row>
    <v-col cols="12">
      <v-skeleton-loader v-if="isLoading" type="card, card, card"></v-skeleton-loader>
      <v-alert
        v-else-if="errorMessage"
        type="error"
        variant="outlined"
        border="start"
        border-color="error"
        role="alert"
      >
        {{ errorMessage }}
      </v-alert>
      <v-alert
        v-else-if="polls.length === 0"
        type="info"
        variant="outlined"
        border="start"
        border-color="info"
        role="status"
      >
        No public polls yet. Be the first to <router-link :to="{ name: 'create' }">create one</router-link>.
      </v-alert>
    </v-col>
  </v-row>

  <v-row v-if="polls.length">
    <v-col
      v-for="poll in polls"
      :key="poll.poll_id"
      cols="12"
      md="6"
      lg="4"
      class="d-flex"
    >
      <PollCard :poll="poll" class="flex-grow-1"></PollCard>
    </v-col>
  </v-row>
</template>

<script setup>
import { onMounted, ref, watch } from 'vue';
import { apiClient } from '../api';
import PollCard from '../components/PollCard.vue';

const polls = ref([]);
const isLoading = ref(true);
const errorMessage = ref('');
const sortOrder = ref('latest');

const fetchPolls = async () => {
  isLoading.value = true;
  errorMessage.value = '';
  try {
    const response = await apiClient.get('/polls/public', {
      params: {
        sort: sortOrder.value,
        limit: 20,
      },
    });
    polls.value = response.data;
  } catch (error) {
    polls.value = [];
    errorMessage.value = error.response?.data?.error || 'Unable to load public polls.';
  } finally {
    isLoading.value = false;
  }
};

onMounted(() => {
  fetchPolls();
});

watch(sortOrder, () => {
  fetchPolls();
});
</script>

<style scoped>
.sort-toggle {
  background-color: rgba(33, 150, 243, 0.08);
  border-radius: 999px;
  padding: 4px;
}
</style>
