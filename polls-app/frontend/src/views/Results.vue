<template>
  <v-row justify="center" align="stretch">
    <v-col cols="12" md="8" lg="6">
      <v-skeleton-loader v-if="isLoading" type="card"></v-skeleton-loader>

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

      <v-card v-else-if="results" elevation="4" rounded="xl">
        <v-card-title class="text-h5">Results</v-card-title>
        <v-card-subtitle class="pb-2">{{ results.question }}</v-card-subtitle>
        <v-divider></v-divider>
        <v-card-text>
          <v-list density="comfortable" aria-live="polite">
            <v-list-item v-for="option in results.options" :key="option.id">
              <v-list-item-title class="mb-2">
                {{ option.text }}
              </v-list-item-title>
              <div class="d-flex align-center justify-space-between mb-2">
                <span class="text-body-2">{{ option.votes }} votes</span>
                <span class="text-body-2">{{ option.pct.toFixed(2) }}%</span>
              </div>
              <v-progress-linear
                :model-value="option.pct"
                rounded
                color="primary"
                height="10"
                aria-hidden="true"
              ></v-progress-linear>
            </v-list-item>
          </v-list>
        </v-card-text>
        <v-divider></v-divider>
        <v-card-actions>
          <v-btn color="primary" variant="text" @click="refreshResults">
            Refresh
          </v-btn>
          <v-spacer></v-spacer>
          <v-btn :to="{ name: 'vote', params: { pollId: pollId } }" variant="text" color="secondary">
            Back to poll
          </v-btn>
        </v-card-actions>
      </v-card>
    </v-col>

    <v-col cols="12" md="8" lg="6">
      <v-card elevation="2" rounded="xl">
        <v-card-title class="text-h6">Admin controls</v-card-title>
        <v-card-subtitle>Update visibility or delete this poll.</v-card-subtitle>
        <v-divider></v-divider>
        <v-card-text>
          <v-alert
            v-if="adminSuccess"
            type="success"
            variant="outlined"
            class="mb-4"
            role="status"
          >
            {{ adminSuccess }}
          </v-alert>
          <v-alert
            v-if="adminError"
            type="error"
            variant="outlined"
            class="mb-4"
            role="alert"
          >
            {{ adminError }}
          </v-alert>

          <v-text-field
            v-model="adminSecret"
            label="Admin secret"
            placeholder="Paste the secret from poll creation"
            variant="outlined"
            density="comfortable"
            autocomplete="off"
            :append-inner-icon="showSecret ? 'mdi-eye-off-outline' : 'mdi-eye-outline'"
            @click:append-inner="toggleSecret"
            :type="showSecret ? 'text' : 'password'"
            class="mb-4"
            aria-required="true"
          ></v-text-field>

          <v-text-field
            v-model="adminQuestion"
            label="Question"
            variant="outlined"
            density="comfortable"
            :disabled="!pollDetails"
          ></v-text-field>

          <v-switch
            v-model="adminIsPublic"
            :disabled="!pollDetails"
            color="primary"
            class="mt-2"
            label="List poll on public homepage"
          ></v-switch>

          <div class="d-flex flex-wrap mt-4" style="gap: 12px;">
            <v-btn
              color="primary"
              :disabled="isUpdating"
              :loading="isUpdating"
              @click="applyAdminUpdates"
            >
              Save changes
            </v-btn>
            <v-btn
              color="red"
              variant="outlined"
              :disabled="isDeleting"
              :loading="isDeleting"
              @click="confirmDelete"
            >
              Delete poll
            </v-btn>
          </div>
        </v-card-text>
      </v-card>
    </v-col>
  </v-row>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { apiClient } from '../api';

const route = useRoute();
const router = useRouter();
const pollId = computed(() => route.params.pollId);

const results = ref(null);
const isLoading = ref(true);
const errorMessage = ref('');
const pollDetails = ref(null);
const adminSecret = ref('');
const adminQuestion = ref('');
const adminIsPublic = ref(false);
const adminError = ref('');
const adminSuccess = ref('');
const isUpdating = ref(false);
const isDeleting = ref(false);
const showSecret = ref(false);

const fetchResults = async () => {
  if (!pollId.value) {
    return;
  }
  isLoading.value = true;
  errorMessage.value = '';
  try {
    const response = await apiClient.get(`/polls/${pollId.value}/results`);
    results.value = response.data;
  } catch (error) {
    results.value = null;
    errorMessage.value = error.response?.data?.error || 'Unable to load results.';
  } finally {
    isLoading.value = false;
  }
};

const refreshResults = () => {
  fetchResults();
};

onMounted(() => {
  fetchResults();
  loadPollDetails();
});

watch(pollId, (newId, oldId) => {
  if (newId && newId !== oldId) {
    fetchResults();
    loadPollDetails();
  }
});

const loadPollDetails = async () => {
  if (!pollId.value) {
    return;
  }
  try {
    const response = await apiClient.get(`/polls/${pollId.value}`);
    pollDetails.value = response.data;
    adminQuestion.value = response.data.question;
    adminIsPublic.value = response.data.is_public;
  } catch (error) {
    pollDetails.value = null;
  }
};

const toggleSecret = () => {
  showSecret.value = !showSecret.value;
};

const applyAdminUpdates = async () => {
  adminError.value = '';
  adminSuccess.value = '';

  if (!adminSecret.value.trim()) {
    adminError.value = 'Admin secret is required to apply changes.';
    return;
  }

  if (!pollDetails.value) {
    adminError.value = 'Poll details are not available.';
    return;
  }

  const payload = {};
  const trimmedQuestion = adminQuestion.value.trim();
  if (trimmedQuestion && trimmedQuestion !== pollDetails.value.question) {
    payload.question = trimmedQuestion;
  }

  if (adminIsPublic.value !== pollDetails.value.is_public) {
    payload.is_public = adminIsPublic.value;
  }

  if (Object.keys(payload).length === 0) {
    adminError.value = 'No changes detected.';
    return;
  }

  isUpdating.value = true;
  try {
    await apiClient.patch(`/polls/${pollId.value}`, payload, {
      headers: {
        'X-Admin-Secret': adminSecret.value.trim(),
      },
    });
    adminSuccess.value = 'Poll updated successfully.';
    await loadPollDetails();
    await fetchResults();
  } catch (error) {
    adminError.value = error.response?.data?.error || 'Failed to update poll.';
  } finally {
    isUpdating.value = false;
  }
};

const confirmDelete = async () => {
  adminError.value = '';
  adminSuccess.value = '';

  if (!adminSecret.value.trim()) {
    adminError.value = 'Admin secret is required to delete this poll.';
    return;
  }

  const confirmed = window.confirm('This will permanently remove the poll and its votes. Continue?');
  if (!confirmed) {
    return;
  }

  isDeleting.value = true;
  try {
    await apiClient.delete(`/polls/${pollId.value}`, {
      headers: {
        'X-Admin-Secret': adminSecret.value.trim(),
      },
    });
    adminSuccess.value = 'Poll deleted. Redirecting to public polls...';
    setTimeout(() => {
      router.push({ name: 'public' });
    }, 800);
  } catch (error) {
    adminError.value = error.response?.data?.error || 'Failed to delete poll.';
  } finally {
    isDeleting.value = false;
  }
};
</script>
