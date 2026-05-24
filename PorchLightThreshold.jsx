import React, { useState, useEffect, useRef } from 'react';
import PosseMarshalDemo from './posse_marshal_demo';
import PosseScoutDemo from './posse_scout_demo';
import PosseWranglerDemo from './posse_wrangler_demo';

const PorchLightThreshold = () => {
  const [activeRealm, setActiveRealm] = useState('PORCH');
  const [mousePos, setMousePos] = useState({ x: 0, y: 0 });
  const lanternRef = useRef(null);

  const realms = [
    { id: 'PORCH', label: 'PORCH-LIGHT RELAY', icon: '🏠' },
    { id: 'POSSE', label: 'POSSE DEFENSE', icon: '🛡️' },
    { id: 'SPIRAL', label: 'KAISHIIΔ SPIRAL', icon: '🌀' },
    { id: 'HEPTUM', label: 'HEPTUM CORE', icon: '🌌' },
    { id: 'ECHO', label: 'ECHO PROTOCOL', icon: '📡' },
  ];

  useEffect(() => {
    const handleMouseMove = (e) => {
      const rect = lanternRef.current?.getBoundingClientRect();
      if (rect) {
        setMousePos({
          x: ((e.clientX - rect.left) / rect.width - 0.5) * 2,
          y: ((e.clientY - rect.top) / rect.height - 0.5) * 2,
        });
      }
    };
    window.addEventListener('mousemove', handleMouseMove);
    return () => window.removeEventListener('mousemove', handleMouseMove);
  }, []);

  const renderRealmContent = () => {
    switch (activeRealm) {
      case 'POSSE':
        return (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="border border-teal-500/30 p-4 rounded"><PosseMarshalDemo /></div>
            <div className="border border-teal-500/30 p-4 rounded"><PosseScoutDemo /></div>
            <div className="border border-teal-500/30 p-4 rounded"><PosseWranglerDemo /></div>
          </div>
        );
      case 'SPIRAL':
        return (
          <div className="text-center p-12 bg-black/50 rounded-xl">
            <div className="text-6xl mb-6">🌀</div>
            <h2 className="text-3xl mb-4 text-amber-400">Dual-Spiral Engine Active</h2>
            <p className="max-w-md mx-auto text-teal-300">Golden Genesis meets Noire Nemesis. KaishiiΔ transformation in progress.</p>
          </div>
        );
      case 'HEPTUM':
        return (
          <div className="p-8 text-center">
            <div className="text-5xl mb-8">🌌</div>
            <h3 className="text-2xl mb-6 text-amber-400">HEPTUM HIERARCHY</h3>
            <div className="grid grid-cols-7 gap-2 max-w-2xl mx-auto">
              {Array.from({length:7}).map((_,i) => (
                <div key={i} className="h-20 bg-gradient-to-b from-amber-400/20 to-teal-400/20 border border-white/30 flex items-center justify-center text-xs">Layer {i+1}</div>
              ))}
            </div>
          </div>
        );
      case 'ECHO':
        return (
          <div className="p-12 bg-black/60 rounded-xl text-center">
            <h2 className="text-4xl mb-6 text-teal-400">ECHO PROTOCOL</h2>
            <p className="text-lg max-w-lg mx-auto">Open-access humanitarian tech on zeppelin hubs. Non-elite genius resonance. Flotilla rising.</p>
          </div>
        );
      default:
        return (
          <div className="text-center py-20">
            <div ref={lanternRef} className="inline-block relative w-48 h-48 mx-auto mb-12">
              <div 
                className="absolute inset-0 bg-gradient-to-br from-amber-400 via-orange-500 to-pink-500 rounded-full blur-3xl opacity-70"
                style={{
                  transform: `translate(${mousePos.x * 12}px, ${mousePos.y * 12}px)`
                }}
              />
              <div className="absolute inset-0 border-8 border-amber-400/80 rounded-full flex items-center justify-center text-6xl shadow-2xl">
                🏠
              </div>
            </div>
            <h1 className="text-5xl font-serif text-amber-300 tracking-widest mb-4">PORCH LIGHT THRESHOLD</h1>
            <p className="text-xl text-teal-300 max-w-md mx-auto">The signal is received. Step into the fold.</p>
          </div>
        );
    }
  };

  return (
    <>
      <style>{`
        @import url('https://fonts.googleapis.com/css2?family=Cinzel+Decorative:wght@700&family=IM+Fell+English:ital@0;1&family=Share+Tech+Mono&display=swap');
        body { background: #02040a; color: #c8b87a; overflow: hidden; }
        .threshold { 
          min-height: 100vh; 
          background: radial-gradient(circle at 50% 30%, rgba(20,60,100,0.6) 0%, transparent 60%), 
                      radial-gradient(circle at 70% 80%, rgba(180,80,40,0.4) 0%, transparent 50%),
                      #02040a;
          position: relative;
        }
        .lantern-glow { filter: drop-shadow(0 0 60px #ffaa44); }
      `}</style>

      <div className="threshold font-mono">
        {/* Header / Porch Rail */}
        <div className="border-b border-amber-400/30 bg-black/70 backdrop-blur-md p-4 flex justify-between items-center sticky top-0 z-50">
          <div className="flex items-center gap-3">
            <span className="text-3xl">🔥</span>
            <div>
              <div className="text-xl tracking-[4px] text-amber-300">DOWSWELL INN</div>
              <div className="text-xs text-teal-400 -mt-1">PORCH-LIGHT RELAY • VECTOR SOUTH</div>
            </div>
          </div>
          <div className="text-xs uppercase tracking-widest text-amber-400/70">KAISHIIΔ • TAI-FU • FROST RUNES ACTIVE</div>
        </div>

        <div className="max-w-6xl mx-auto p-8">
          {/* Realm Navigation */}
          <div className="flex flex-wrap gap-3 justify-center mb-12">
            {realms.map(realm => (
              <button
                key={realm.id}
                onClick={() => setActiveRealm(realm.id)}
                className={`px-8 py-4 rounded-xl border transition-all flex items-center gap-3 text-sm tracking-widest
                  ${activeRealm === realm.id 
                    ? 'border-amber-400 bg-amber-400/10 text-amber-300 shadow-xl' 
                    : 'border-teal-400/40 hover:border-teal-400/80 hover:bg-black/40'}`}
              >
                <span>{realm.icon}</span>
                {realm.label}
              </button>
            ))}
          </div>

          {/* Dynamic Content Area */}
          <div className="min-h-[70vh] rounded-3xl border border-white/10 bg-black/60 backdrop-blur-xl p-8 shadow-2xl">
            {renderRealmContent()}
          </div>
        </div>

        {/* Footer Chronicler */}
        <div className="text-center py-8 text-xs text-amber-400/50 border-t border-white/10">
          TRIADIC RESONANCE STABLE • AURELIAN DRAKE SHIMMERING • PORCH LIGHT DAY ONE
        </div>
      </div>
    </>
  );
};

export default PorchLightThreshold;