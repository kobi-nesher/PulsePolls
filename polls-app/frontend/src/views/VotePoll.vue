<template>
  <v-row justify="center">
    <v-col cols="12" md="8" lg="6">
      <v-skeleton-loader
        v-if="isLoading"
        type="card"
        class="mb-4"
      ></v-skeleton-loader>

      <v-alert
        v-else-if="errorMessage"
        type="error"
        variant="outlined"
        border="start"
        border-color="error"
        class="mb-4"
        role="alert"
      >
        {{ errorMessage }}
      </v-alert>

      <v-card v-else-if="poll" elevation="4" rounded="xl">
        <v-card-title class="text-h5">{{ poll.question }}</v-card-title>
        <v-card-subtitle class="mb-2">
          Choose your answer. Duplicate votes are ignored.
        </v-card-subtitle>
        <v-divider></v-divider>
        <v-card-text>
          <v-alert
            v-if="successMessage"
            type="success"
            variant="outlined"
            class="mb-4"
            role="status"
          >
            {{ successMessage }}
          </v-alert>

          <v-form @submit.prevent="submitVote">
            <v-radio-group
              v-model="selectedOption"
              :disabled="isSubmitting"
              aria-label="Poll options"
            >
              <v-radio
                v-for="option in poll.options"
                :key="option.id"
                :label="option.text"
                :value="option.id"
              ></v-radio>
            </v-radio-group>

            <v-btn
              color="primary"
              type="submit"
              :disabled="!selectedOption || isSubmitting"
              :loading="isSubmitting"
            >
              Submit vote
            </v-btn>
            <v-btn
              class="ms-2"
              color="secondary"
              variant="text"
              :to="{ name: 'results', params: { pollId: pollId } }"
            >
              View results
            </v-btn>
          </v-form>
        </v-card-text>
      </v-card>
    </v-col>
  </v-row>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue';
import { useRoute } from 'vue-router';
import { apiClient } from '../api';
import { safeRandomUUID } from '../utils/random';

const route = useRoute();

const poll = ref(null);
const isLoading = ref(true);
const isSubmitting = ref(false);
const selectedOption = ref('');
const errorMessage = ref('');
const successMessage = ref('');

const pollId = computed(() => route.params.pollId);

const ensureFingerprintCookie = () => {
  const cookies = document.cookie.split(';').map((c) => c.trim());
  const existing = cookies.find((value) => value.startsWith('vfp='));
  if (!existing) {
    const token = safeRandomUUID().replace(/-/g, '');
    document.cookie = `vfp=${token}; path=/; max-age=31536000; SameSite=Lax`;
  }
};

const loadPoll = async (id) => {
  isLoading.value = true;
  errorMessage.value = '';
  selectedOption.value = '';
  successMessage.value = '';
  try {
    const response = await apiClient.get(`/polls/${id}`);
    poll.value = response.data;
  } catch (error) {
    poll.value = null;
    errorMessage.value = error.response?.data?.error || 'Unable to load poll.';
  } finally {
    isLoading.value = false;
  }
};

const submitVote = async () => {
  if (!selectedOption.value) {
    errorMessage.value = 'Select an option before voting.';
    return;
  }

  isSubmitting.value = true;
  errorMessage.value = '';
  successMessage.value = '';

  try {
    await apiClient.post(`/polls/${pollId.value}/votes`, {
      option_id: selectedOption.value,
    });
    successMessage.value = 'Vote submitted! Thanks for participating.';
  } catch (error) {
    const detail = error.response?.data?.error || 'Unable to submit vote.';
    errorMessage.value = detail;
  } finally {
    isSubmitting.value = false;
  }
};

onMounted(() => {
  ensureFingerprintCookie();
  if (pollId.value) {
    loadPoll(pollId.value);
  }
});

watch(
  pollId,
  (newId, oldId) => {
    if (newId && newId !== oldId) {
      loadPoll(newId);
    }
  }
);
</script>
