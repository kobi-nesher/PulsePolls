<template>
  <v-row justify="center">
    <v-col cols="12" md="8" lg="6">
      <v-card elevation="4" rounded="xl">
        <v-card-title class="text-h5">Create a Poll</v-card-title>
        <v-card-subtitle>Craft a question and share it instantly.</v-card-subtitle>
        <v-divider></v-divider>
        <v-card-text>
          <v-alert
            v-if="errorMessage"
            type="error"
            variant="outlined"
            class="mb-4"
            role="alert"
          >
            {{ errorMessage }}
          </v-alert>

          <v-form @submit.prevent="submitPoll" ref="formRef">
            <v-text-field
              v-model="question"
              label="Question"
              prepend-inner-icon="mdi-help-circle-outline"
              variant="outlined"
              density="comfortable"
              :rules="[rules.required]"
              aria-required="true"
            ></v-text-field>

            <div class="mb-4">
              <label class="text-subtitle-1 font-weight-medium d-block mb-2">
                Options
              </label>
              <v-row dense>
                <v-col v-for="(option, index) in options" :key="option.id" cols="12" class="pb-2">
                  <v-text-field
                    v-model="option.text"
                    :label="`Option ${index + 1}`"
                    variant="outlined"
                    density="comfortable"
                    :rules="[rules.required]"
                    clearable
                    aria-required="true"
                  ></v-text-field>
                </v-col>
              </v-row>
              <div class="d-flex gap-2">
                <v-btn color="primary" variant="tonal" @click="addOption" aria-label="Add option">
                  <v-icon start>mdi-plus</v-icon>Add option
                </v-btn>
                <v-btn
                  color="secondary"
                  variant="text"
                  @click="removeOption"
                  :disabled="options.length <= 2"
                  aria-label="Remove last option"
                >
                  <v-icon start>mdi-minus</v-icon>Remove last
                </v-btn>
              </div>
            </div>

            <v-switch
              v-model="isPublic"
              label="List poll on public homepage"
              inset
              color="primary"
            ></v-switch>

            <v-btn
              color="primary"
              class="mt-4"
              type="submit"
              :loading="isSubmitting"
              :disabled="isSubmitting"
            >
              Create poll
            </v-btn>
          </v-form>
        </v-card-text>
      </v-card>

      <v-card v-if="createdPoll" class="mt-6" color="grey-lighten-4" variant="tonal">
        <v-card-title class="text-h6 text-primary">Poll ready to share</v-card-title>
        <v-card-text>
          <p class="mb-2 bg-primary text-white pa-2 rounded">Share this link with participants:</p>
          <v-alert type="info" variant="outlined" class="mb-4 d-flex align-center" border="start" border-color="primary">
            <code class="flex-grow-1">{{ createdPoll.share_url }}</code>
            <v-btn
              icon="mdi-content-copy"
              size="small"
              variant="text"
              @click="copyToClipboard(createdPoll.share_url)"
              aria-label="Copy share link"
            ></v-btn>
          </v-alert>
          <p class="mb-2 bg-warning text-white pa-2 rounded">Admin secret — required to edit or delete:</p>
          <v-alert type="warning" variant="outlined" class="d-flex align-center" border="start" border-color="warning">
            <code class="flex-grow-1">{{ createdPoll.admin_secret }}</code>
            <v-btn
              icon="mdi-content-copy"
              size="small"
              variant="text"
              @click="copyToClipboard(createdPoll.admin_secret)"
              aria-label="Copy admin secret"
            ></v-btn>
          </v-alert>
          <p class="text-body-2 mt-4">
            Save the admin secret in a secure place. Anyone with this value can manage the poll.
          </p>
        </v-card-text>
      </v-card>
    </v-col>
  </v-row>
</template>

<script setup>
import { reactive, ref } from 'vue';
import { apiClient } from '../api';
import { safeRandomUUID } from '../utils/random';

const question = ref('');
const options = reactive([
  { id: safeRandomUUID(), text: '' },
  { id: safeRandomUUID(), text: '' },
]);
const isPublic = ref(true);
const createdPoll = ref(null);
const isSubmitting = ref(false);
const errorMessage = ref('');
const formRef = ref(null);

const rules = {
  required: (value) => !!String(value).trim() || 'This field is required',
};

const resetForm = () => {
  question.value = '';
  options.splice(0, options.length, { id: safeRandomUUID(), text: '' }, { id: safeRandomUUID(), text: '' });
  isPublic.value = true;
};

const addOption = () => {
  options.push({ id: safeRandomUUID(), text: '' });
};

const removeOption = () => {
  if (options.length > 2) {
    options.pop();
  }
};

const copyToClipboard = async (text) => {
  try {
    if (!text) {
      console.error('No text to copy');
      return;
    }
    await navigator.clipboard.writeText(String(text));
    console.log('Copied to clipboard:', text);
  } catch (err) {
    console.error('Failed to copy:', err);
    // Fallback for older browsers or non-secure contexts
    const textArea = document.createElement('textarea');
    textArea.value = text;
    textArea.style.position = 'fixed';
    textArea.style.left = '-999999px';
    document.body.appendChild(textArea);
    textArea.select();
    try {
      document.execCommand('copy');
      console.log('Copied using fallback method:', text);
    } catch (fallbackErr) {
      console.error('Fallback copy failed:', fallbackErr);
    }
    document.body.removeChild(textArea);
  }
};

const submitPoll = async () => {
  errorMessage.value = '';
  createdPoll.value = null;

  const validOptions = options
    .map((option) => option.text.trim())
    .filter((text) => text.length > 0);

  if (!question.value.trim()) {
    errorMessage.value = 'Question is required.';
    return;
  }

  if (validOptions.length < 2) {
    errorMessage.value = 'Provide at least two options.';
    return;
  }

  isSubmitting.value = true;
  try {
    const response = await apiClient.post('/polls', {
      question: question.value.trim(),
      options: validOptions,
      is_public: isPublic.value,
    });
    createdPoll.value = response.data;
    resetForm();
  } catch (error) {
    const detail = error.response?.data?.error || 'Unable to create poll.';
    errorMessage.value = detail;
  } finally {
    isSubmitting.value = false;
  }
};
</script>

<style scoped>
.gap-2 {
  gap: 8px;
}
</style>
