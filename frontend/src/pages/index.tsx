
export default function Home() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-900 via-gray-800 to-black">
      <div className="max-w-7xl mx-auto px-4 py-20">
        <div className="text-center mb-16">
          <h1 className="text-6xl font-bold text-white mb-4">World Engine IDE</h1>
          <p className="text-2xl text-gray-400 mb-8">
            Full-stack development platform for games, stories, and interactive experiences
          </p>
          
          <div className="flex justify-center gap-4 mb-16">
            <button className="px-8 py-3 bg-blue-600 hover:bg-blue-700 text-white rounded-lg font-semibold">
              Get Started
            </button>
            <button className="px-8 py-3 bg-gray-700 hover:bg-gray-600 text-white rounded-lg font-semibold">
              Documentation
            </button>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-8 mb-16">
          {features.map((feature, i) => (
            <div key={i} className="bg-gray-800 rounded-lg p-6">
              <div className="text-4xl mb-4">{feature.icon}</div>
              <h3 className="text-xl font-bold text-white mb-2">{feature.title}</h3>
              <p className="text-gray-400">{feature.description}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

const features = [
  {
    icon: '🎮',
    title: 'Game Engine',
    description: 'Real-time 3D rendering with C++/C# physics simulation',
  },
  {
    icon: '📖',
    title: 'Story Builder',
    description: 'Create narrative-driven interactive experiences',
  },
  {
    icon: '🧮',
    title: 'Math & Language',
    description: 'Advanced tools for equations, NLP, and localization',
  },
  {
    icon: '⚡',
    title: 'Real-time Sync',
    description: 'WebSocket-powered collaboration and live updates',
  },
  {
    icon: '🖼️',
    title: 'Multi-view Rendering',
    description: 'iframe mirror vision for split-view development',
  },
  {
    icon: '🚀',
    title: 'Full-stack Ready',
    description: 'TypeScript, React, FastAPI, and C++ all integrated',
  },
];
