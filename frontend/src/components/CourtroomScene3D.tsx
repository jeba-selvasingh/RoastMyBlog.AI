import { Canvas } from "@react-three/fiber";
import { Environment, Float, OrbitControls, RoundedBox, Text } from "@react-three/drei";

type Props = {
  activeSpeaker: "advocate" | "devil_advocate" | null;
};

function AgentPodium({
  position,
  color,
  label,
  active
}: {
  position: [number, number, number];
  color: string;
  label: string;
  active: boolean;
}) {
  return (
    <group position={position}>
      <RoundedBox args={[2, 1, 1.4]} radius={0.08} smoothness={4} position={[0, 0.5, 0]}>
        <meshStandardMaterial color="#e2e8f0" metalness={0.2} roughness={0.4} />
      </RoundedBox>
      <Float speed={1.5} rotationIntensity={0.15} floatIntensity={0.3}>
        <mesh position={[0, 1.35, 0]}>
          <sphereGeometry args={[0.35, 32, 32]} />
          <meshStandardMaterial
            color={color}
            emissive={active ? color : "#000000"}
            emissiveIntensity={active ? 0.65 : 0}
            metalness={0.25}
            roughness={0.25}
          />
        </mesh>
      </Float>
      <Text
        position={[0, 0.05, 0.75]}
        fontSize={0.14}
        color={active ? "#1d4ed8" : "#475569"}
        anchorX="center"
        anchorY="middle"
      >
        {label}
      </Text>
    </group>
  );
}

export function CourtroomScene3D({ activeSpeaker }: Props) {
  return (
    <div className="scene-wrap">
      <Canvas camera={{ position: [0, 4.5, 8.5], fov: 48 }}>
        <ambientLight intensity={0.5} color="#ffffff" />
        <spotLight position={[0, 8, 1]} intensity={2.2} color="#f8fbff" angle={0.38} penumbra={0.6} />
        <directionalLight position={[6, 5, 4]} intensity={0.75} color="#e5efff" />

        <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
          <planeGeometry args={[20, 20]} />
          <meshStandardMaterial color="#f1f5f9" roughness={0.95} metalness={0.04} />
        </mesh>

        <RoundedBox args={[4.2, 1.3, 1.4]} radius={0.1} smoothness={4} position={[0, 0.65, -2.2]}>
          <meshStandardMaterial color="#dbeafe" metalness={0.18} roughness={0.5} />
        </RoundedBox>
        <Text position={[0, 1.7, -1.5]} fontSize={0.23} color="#1e3a8a" anchorX="center" anchorY="middle">
          Grand Arbiter Bench
        </Text>

        <AgentPodium
          position={[-2.6, 0, 0.8]}
          color="#3b82f6"
          label="The Advocate"
          active={activeSpeaker === "advocate"}
        />
        <AgentPodium
          position={[2.6, 0, 0.8]}
          color="#ef4444"
          label="Devil's Advocate"
          active={activeSpeaker === "devil_advocate"}
        />

        <Environment preset="city" />
        <OrbitControls enablePan={false} minDistance={6} maxDistance={11} minPolarAngle={0.8} maxPolarAngle={1.35} />
      </Canvas>
    </div>
  );
}
