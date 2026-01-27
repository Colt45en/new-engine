import api from './api';

export interface World {
  id: string;
  name: string;
  description: string;
  created_at: string;
}

export interface WorldCreate {
  name: string;
  description: string;
}

export const worldService = {
  async listWorlds(): Promise<World[]> {
    const { data } = await api.get('/api/worlds');
    return data;
  },

  async createWorld(world: WorldCreate): Promise<World> {
    const { data } = await api.post('/api/worlds', world);
    return data;
  },

  async getWorld(worldId: string): Promise<World> {
    const { data } = await api.get(`/api/worlds/${worldId}`);
    return data;
  },

  async updateWorld(worldId: string, world: WorldCreate): Promise<World> {
    const { data } = await api.put(`/api/worlds/${worldId}`, world);
    return data;
  },

  async deleteWorld(worldId: string): Promise<void> {
    await api.delete(`/api/worlds/${worldId}`);
  },
};
