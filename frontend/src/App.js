import React, { Suspense } from 'react';
import { Canvas } from '@react-three/fiber';
import { OrbitControls, Environment, ContactShadows, PerspectiveCamera } from '@react-three/drei';
import CognitiveSpace from './components/CognitiveSpace';
import HUD from './components/HUD';
import InputPanel from './components/InputPanel';
import { useCognitiveStore } from './store/cognitiveStore';

function App() {
  const { connectWebSocket } = useCognitiveStore();

  React.useEffect(() => {
    connectWebSocket('ws://localhost:8001/ws/cognitive');
  }, [connectWebSocket]);

  return (
    <div style={{ 
      width: '100vw', 
      height: '100vh', 
      position: 'relative',
      background: 'linear-gradient(135deg, #0f0f23 0%, #1a1a3e 50%, #0d0d1a 100%)',
      overflow: 'hidden'
    }}>
      {/* Animated background gradient */}
      <div style={{
        position: 'absolute',
        top: 0,
        left: 0,
        right: 0,
        bottom: 0,
        background: 'radial-gradient(circle at 30% 30%, rgba(79, 70, 229, 0.15) 0%, transparent 50%), radial-gradient(circle at 70% 70%, rgba(139, 92, 246, 0.1) 0%, transparent 50%)',
        pointerEvents: 'none',
        zIndex: 0
      }} />

      {/* 3D Canvas */}
      <Canvas
        shadows
        camera={{ position: [0, 0, 15], fov: 50 }}
        gl={{ 
          antialias: true, 
          alpha: true,
          powerPreference: "high-performance"
        }}
        style={{ position: 'absolute', top: 0, left: 0, zIndex: 1 }}
      >
        <Suspense fallback={null}>
          <ambientLight intensity={0.5} />
          <spotLight 
            position={[10, 10, 10]} 
            angle={0.15} 
            penumbra={1} 
            intensity={1} 
            castShadow 
          />
          <pointLight position={[-10, -10, -10]} intensity={0.5} color="#4a90e2" />
          
          <PerspectiveCamera makeDefault position={[0, 0, 15]} />
          
          <OrbitControls 
            enableDamping 
            dampingFactor={0.05}
            minDistance={5}
            maxDistance={30}
            maxPolarAngle={Math.PI / 2}
          />
          
          <Environment preset="city" />
          <CognitiveSpace />
          
          <ContactShadows 
            position={[0, -5, 0]} 
            opacity={0.3} 
            scale={20} 
            blur={2.5} 
          />
        </Suspense>
      </Canvas>

      {/* Glass UI Overlay */}
      <div style={{
        position: 'absolute',
        top: 0,
        left: 0,
        right: 0,
        bottom: 0,
        zIndex: 10,
        pointerEvents: 'none'
      }}>
        <HUD />
        <InputPanel />
      </div>
    </div>
  );
}

export default App;
