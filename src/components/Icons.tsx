import React from 'react';
import { View } from 'react-native';

// Ícones desenhados com Views para não instalar nenhuma dependência nova.
type IconProps = { size?: number; color?: string };

export const COR_PRIMARIA = '#FF2D40';

export function SearchIcon({ size = 24, color = '#000' }: IconProps) {
  const circulo = size * 0.7;
  const borda = Math.max(2, size * 0.1);
  return (
    <View style={{ width: size, height: size }}>
      <View
        style={{
          width: circulo,
          height: circulo,
          borderRadius: circulo / 2,
          borderWidth: borda,
          borderColor: color,
        }}
      />
      <View
        style={{
          position: 'absolute',
          width: size * 0.38,
          height: borda,
          borderRadius: borda,
          backgroundColor: color,
          right: -size * 0.04,
          bottom: size * 0.1,
          transform: [{ rotate: '45deg' }],
        }}
      />
    </View>
  );
}

export function PersonIcon({ size = 40, color = '#000' }: IconProps) {
  const cabeca = size * 0.45;
  return (
    <View style={{ width: size, height: size, alignItems: 'center' }}>
      <View
        style={{ width: cabeca, height: cabeca, borderRadius: cabeca / 2, backgroundColor: color }}
      />
      <View
        style={{
          marginTop: size * 0.06,
          width: size,
          height: size * 0.42,
          borderTopLeftRadius: size * 0.5,
          borderTopRightRadius: size * 0.5,
          borderBottomLeftRadius: size * 0.08,
          borderBottomRightRadius: size * 0.08,
          backgroundColor: color,
        }}
      />
    </View>
  );
}

export function BellIcon({ size = 30, color = '#0b0014' }: IconProps) {
  return (
    <View style={{ width: size, height: size, alignItems: 'center' }}>
      <View
        style={{
          width: size * 0.72,
          height: size * 0.68,
          borderTopLeftRadius: size * 0.36,
          borderTopRightRadius: size * 0.36,
          backgroundColor: color,
        }}
      />
      <View
        style={{
          width: size,
          height: size * 0.12,
          borderRadius: size * 0.06,
          backgroundColor: color,
        }}
      />
      <View
        style={{
          marginTop: size * 0.03,
          width: size * 0.28,
          height: size * 0.14,
          borderBottomLeftRadius: size * 0.14,
          borderBottomRightRadius: size * 0.14,
          backgroundColor: color,
        }}
      />
    </View>
  );
}

export function DocumentIcon({ size = 28, color = '#000' }: IconProps) {
  const borda = Math.max(2, size * 0.08);
  const linha = { height: borda, borderRadius: borda, backgroundColor: color, marginTop: size * 0.12 };
  return (
    <View
      style={{
        width: size * 0.78,
        height: size,
        borderWidth: borda,
        borderColor: color,
        borderRadius: size * 0.1,
        paddingHorizontal: size * 0.1,
        paddingTop: size * 0.04,
      }}
    >
      <View style={linha} />
      <View style={linha} />
      <View style={linha} />
      <View style={[linha, { width: '60%' }]} />
    </View>
  );
}

export function PlusIcon({ size = 28, color = '#000' }: IconProps) {
  const espessura = size * 0.22;
  return (
    <View style={{ width: size, height: size, alignItems: 'center', justifyContent: 'center' }}>
      <View style={{ position: 'absolute', width: size, height: espessura, backgroundColor: color }} />
      <View style={{ position: 'absolute', width: espessura, height: size, backgroundColor: color }} />
    </View>
  );
}
