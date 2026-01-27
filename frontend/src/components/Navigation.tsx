import Link from 'next/link';
import React from 'react';

export const Navigation: React.FC = () => {
  return (
    <nav className="bg-gray-800 border-b border-gray-700 sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-16">
          <div className="flex items-center">
            <Link href="/" className="text-white font-bold text-xl">
              🌍 World Engine IDE
            </Link>
          </div>

          <div className="flex space-x-8">
            <Link href="/" className="text-gray-300 hover:text-white transition">
              Dashboard
            </Link>
            <Link href="/worlds" className="text-gray-300 hover:text-white transition">
              Worlds
            </Link>
            <Link href="/editor" className="text-gray-300 hover:text-white transition">
              Editor
            </Link>
            <Link href="/render" className="text-gray-300 hover:text-white transition">
              Render
            </Link>
            <Link href="/settings" className="text-gray-300 hover:text-white transition">
              Settings
            </Link>
          </div>
        </div>
      </div>
    </nav>
  );
};

export default Navigation;
