import React, { useRef, useState } from 'react';
import { useFrame } from '@react-three/fiber';
import { Sphere, Torus, Box, Text, Float, MeshDistortMaterial } from '@react-three/drei';
import * as THREE from 'three';
import { useCognitiveStore } from '../store/cognitiveStore';

function CognitiveCore({ position }) {
  const meshRef = useRef();
  const { phase } = useCognitiveStore();
  
  const getPhaseColor = () => {
    const colors = {
      idle: '#4a90e2',
      perceive: '#e24a90',
      understand: '#90e24a',
      remember: '#e2a04a',
      reason: '#4ae2e2',
      plan: '#a04ae2',
      execute: '#e24a4a',
      verify: '#4ae290',
      reflect: '#e2e24a',
      learn: '#e2904a',
      improve: '#904ae2'
    };
    return colors[phase] || colors.idle;
  };
  
  useFrame((state) => {
    if (meshRef.current) {
      meshRef.current.rotation.y += 0.005;
      meshRef.current.rotation.x += 0.002;
      
      // Pulse effect based on phase
      const scale = 1 + Math.sin(state.clock.elapsedTime * 2) * 0.1;
      meshRef.current.scale.set(scale, scale, scale);
    }
  });
  
  return (
    <group position={position}>
      {/* Core sphere */}
      <Sphere ref={meshRef} args={[1.5, 32, 32]}>
        <MeshDistortMaterial
          color={getPhaseColor()}
          attach="material"
          distort={0.3}
          speed={2}
          roughness={0.2}
          metalness={0.8}
        />
      </Sphere>
      
      {/* Inner glow */}
      <Sphere args={[1.2, 32, 32]}>
        <meshBasicMaterial
          color={getPhaseColor()}
          transparent
          opacity={0.3}
        />
      </Sphere>
      
      {/* Phase label */}
      <Text
        position={[0, 2.5, 0]}
        fontSize={0.3}
        color={getPhaseColor()}
        anchorX="center"
        anchorY="middle"
      >
        {phase.toUpperCase()}
      </Text>
    </group>
  );
}

function MemoryNode({ position, color, label, onClick }) {
  const meshRef = useRef();
  const [hovered, setHovered] = useState(false);
  
  useFrame((state) => {
    if (meshRef.current) {
      meshRef.current.rotation.y += 0.01;
      meshRef.current.position.y = position[1] + Math.sin(state.clock.elapsedTime + position[0]) * 0.2;
    }
  });
  
  return (
    <group position={position}>
      <Float floatIntensity={0.5} rotationIntensity={0.5}>
        <Torus
          ref={meshRef}
          args={[0.5, 0.2, 16, 32]}
          onClick={onClick}
          onPointerOver={() => setHovered(true)}
          onPointerOut={() => setHovered(false)}
        >
          <meshStandardMaterial
            color={hovered ? '#ffffff' : color}
            emissive={color}
            emissiveIntensity={hovered ? 0.5 : 0.2}
            metalness={0.8}
            roughness={0.2}
          />
        </Torus>
        
        {label && (
          <Text
            position={[0, 1, 0]}
            fontSize={0.2}
            color={hovered ? '#ffffff' : color}
            anchorX="center"
            anchorY="middle"
          >
            {label}
          </Text>
        )}
      </Float>
    </group>
  );
}

function KnowledgeCluster({ position, size = 0.3 }) {
  const groupRef = useRef();
  
  useFrame((state) => {
    if (groupRef.current) {
      groupRef.current.rotation.y += 0.003;
      groupRef.current.rotation.x += 0.001;
    }
  });
  
  const particles = Array.from({ length: 8 }, (_, i) => ({
    position: [
      Math.cos(i * Math.PI / 4) * 2,
      Math.sin(i * Math.PI / 4) * 2,
      Math.sin(i * Math.PI / 2) * 2
    ],
    color: ['#4a90e2', '#e24a90', '#90e24a', '#e2a04a'][i % 4]
  }));
  
  return (
    <group position={position} ref={groupRef}>
      {particles.map((particle, i) => (
        <Sphere
          key={i}
          position={particle.position}
          args={[size, 16, 16]}
        >
          <meshStandardMaterial
            color={particle.color}
            emissive={particle.color}
            emissiveIntensity={0.3}
            metalness={0.6}
            roughness={0.4}
          />
        </Sphere>
      ))}
      
      {/* Connecting lines */}
      {particles.map((particle, i) => (
        <line key={i}>
          <bufferGeometry
            attach="geometry"
            vertices={[new THREE.Vector3(0, 0, 0), new THREE.Vector3(...particle.position)]}
          />
          <lineBasicMaterial
            attach="material"
            color={particle.color}
            transparent
            opacity={0.3}
          />
        </line>
      ))}
    </group>
  );
}

function ActiveTask({ position, label }) {
  const meshRef = useRef();
  
  useFrame((state) => {
    if (meshRef.current) {
      meshRef.current.rotation.z += 0.02;
      meshRef.current.scale.setScalar(1 + Math.sin(state.clock.elapsedTime * 3) * 0.1);
    }
  });
  
  return (
    <group position={position}>
      <Box ref={meshRef} args={[0.8, 0.8, 0.8]}>
        <meshStandardMaterial
          color="#ff6b6b"
          emissive="#ff6b6b"
          emissiveIntensity={0.3}
          metalness={0.7}
          roughness={0.3}
        />
      </Box>
      
      {label && (
        <Text
          position={[0, 1, 0]}
          fontSize={0.15}
          color="#ff6b6b"
          anchorX="center"
          anchorY="middle"
        >
          {label}
        </Text>
      )}
    </group>
  );
}

export default function CognitiveSpace() {
  const { workingMemoryCount, activeTasks } = useCognitiveStore();
  
  return (
    <group>
      {/* Cognitive Core - Center */}
      <CognitiveCore position={[0, 0, 0]} />
      
      {/* Memory Nodes - Orbiting */}
      <MemoryNode
        position={[4, 2, 0]}
        color="#4a90e2"
        label="Working Memory"
      />
      <MemoryNode
        position={[-4, 2, 0]}
        color="#e24a90"
        label="Long-term Memory"
      />
      <MemoryNode
        position={[0, 4, 2]}
        color="#90e24a"
        label="Semantic Memory"
      />
      <MemoryNode
        position={[0, -4, 2]}
        color="#e2a04a"
        label="Procedural Memory"
      />
      
      {/* Knowledge Clusters */}
      <KnowledgeCluster position={[6, -2, -2]} />
      <KnowledgeCluster position={[-6, -2, -2]} size={0.2} />
      
      {/* Active Tasks */}
      {activeTasks.slice(0, 3).map((task, i) => (
        <ActiveTask
          key={i}
          position={[
            Math.cos(i * Math.PI * 2 / 3) * 5,
            Math.sin(i * Math.PI * 2 / 3) * 5,
            -3
          ]}
          label={task.name || `Task ${i + 1}`}
        />
      ))}
      
      {/* Working Memory Indicator */}
      <group position={[0, -6, 0]}>
        <Sphere args={[0.5, 16, 16]}>
          <meshStandardMaterial
            color="#4ae2e2"
            emissive="#4ae2e2"
            emissiveIntensity={0.5}
          />
        </Sphere>
        <Text
          position={[0, 1, 0]}
          fontSize={0.2}
          color="#4ae2e2"
          anchorX="center"
          anchorY="middle"
        >
          Working Memory: {workingMemoryCount}
        </Text>
      </group>
    </group>
  );
}
