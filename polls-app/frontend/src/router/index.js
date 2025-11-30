import { createRouter, createWebHistory } from 'vue-router';

import CreatePoll from '../views/CreatePoll.vue';
import PublicIndex from '../views/PublicIndex.vue';
import Results from '../views/Results.vue';
import VotePoll from '../views/VotePoll.vue';

const routes = [
  {
    path: '/',
    name: 'public',
    component: PublicIndex,
  },
  {
    path: '/create',
    name: 'create',
    component: CreatePoll,
  },
  {
    path: '/p/:pollId',
    name: 'vote',
    component: VotePoll,
    props: true,
  },
  {
    path: '/p/:pollId/results',
    name: 'results',
    component: Results,
    props: true,
  },
  {
    path: '/:pathMatch(.*)*',
    redirect: '/',
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior() {
    return { top: 0 };
  },
});

export default router;
