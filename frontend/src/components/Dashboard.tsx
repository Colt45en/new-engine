import React from 'react';

export const Dashboard: React.FC = () => {
  return (
    <div className="min-h-screen bg-gray-900 text-white p-8">
      <h1 className="text-4xl font-bold mb-8">World Engine Dashboard</h1>
      
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        {/* Stats Cards */}
        <div className="bg-gray-800 rounded-lg p-6">
          <h3 className="text-gray-400 text-sm font-semibold mb-2">Active Worlds</h3>
          <p className="text-3xl font-bold">0</p>
        </div>
        
        <div className="bg-gray-800 rounded-lg p-6">
          <h3 className="text-gray-400 text-sm font-semibold mb-2">Total Entities</h3>
          <p className="text-3xl font-bold">0</p>
        </div>
        
        <div className="bg-gray-800 rounded-lg p-6">
          <h3 className="text-gray-400 text-sm font-semibold mb-2">Connected Users</h3>
          <p className="text-3xl font-bold">0</p>
        </div>
        
        <div className="bg-gray-800 rounded-lg p-6">
          <h3 className="text-gray-400 text-sm font-semibold mb-2">WebSocket Status</h3>
          <p className="text-green-400 font-semibold">Connected</p>
        </div>
      </div>

      {/* Features Section */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-gray-800 rounded-lg p-6">
          <h2 className="text-2xl font-bold mb-4">🎮 Game Engine</h2>
          <p className="text-gray-300">Real-time 3D rendering with physics simulation</p>
        </div>
        
        <div className="bg-gray-800 rounded-lg p-6">
          <h2 className="text-2xl font-bold mb-4">📖 Story Builder</h2>
          <p className="text-gray-300">Create narrative-driven experiences</p>
        </div>
        
        <div className="bg-gray-800 rounded-lg p-6">
          <h2 className="text-2xl font-bold mb-4">🧮 Math Tools</h2>
          <p className="text-gray-300">Advanced equation solving and visualization</p>
        </div>
        
        <div className="bg-gray-800 rounded-lg p-6">
          <h2 className="text-2xl font-bold mb-4">📝 Language Processing</h2>
          <p className="text-gray-300">NLP tools and localization support</p>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
