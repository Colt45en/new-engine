
export default function Worlds() {
  return (
    <div className="min-h-screen bg-gray-900 text-white p-8">
      <h1 className="text-4xl font-bold mb-8">Worlds</h1>
      
      <div className="mb-8">
        <button className="px-6 py-3 bg-blue-600 hover:bg-blue-700 rounded-lg font-semibold">
          + Create New World
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {/* World cards will be rendered here */}
        <div className="bg-gray-800 rounded-lg p-6 hover:bg-gray-700 cursor-pointer transition">
          <h3 className="text-xl font-bold mb-2">No worlds yet</h3>
          <p className="text-gray-400">Create your first world to get started</p>
        </div>
      </div>
    </div>
  );
}
