<template>
  <v-card class="poll-card" elevation="2" rounded="lg">
    <v-card-title class="text-h6">{{ poll.question }}</v-card-title>
    <v-card-subtitle>
      Created {{ createdLabel }} • {{ poll.options.length }} options
    </v-card-subtitle>
    <v-card-text>
      <v-chip
        v-if="poll.is_public"
        color="green"
        variant="flat"
        size="small"
        class="me-2"
      >
        Public
      </v-chip>
      <v-chip
        v-else
        color="grey"
        variant="outlined"
        size="small"
      >
        Private link
      </v-chip>
    </v-card-text>
    <v-card-actions>
      <v-btn
        :to="{ name: 'vote', params: { pollId: poll.poll_id } }"
        color="primary"
        variant="flat"
      >
        Vote
      </v-btn>
      <v-btn
        :to="{ name: 'results', params: { pollId: poll.poll_id } }"
        color="secondary"
        variant="text"
      >
        Results
      </v-btn>
    </v-card-actions>
  </v-card>
</template>

<script setup>
import { computed } from 'vue';

const props = defineProps({
  poll: {
    type: Object,
    required: true,
  },
});

const createdLabel = computed(() => {
  const created = props.poll.created_at ? new Date(props.poll.created_at) : null;
  if (!created || Number.isNaN(created.getTime())) {
    return 'recently';
  }
  return created.toLocaleString();
});
</script>

<style scoped>
.poll-card {
  min-height: 180px;
}
</style>
