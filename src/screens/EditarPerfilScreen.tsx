import React from 'react';
import { View, Text, TextInput, TouchableOpacity } from 'react-native';
import { NativeStackScreenProps } from '@react-navigation/native-stack';
import { RootStackParamList } from '../types/navigation';

type Props = NativeStackScreenProps<RootStackParamList, 'EditarPerfil'>;

export default function EditarPerfilScreen({ navigation }: Props) {
  return (
    <View className="flex-1 justify-center items-center bg-white px-6">
      <Text className="text-black text-2xl font-bold mb-6">Editar Perfil</Text>

      <TextInput
        defaultValue="Nome Usuário"
        placeholderTextColor="#6b7280"
        className="justify-center bg-white text-black p-4 rounded-xl mb-4 border border-gray-400 w-full"
      />

      <TouchableOpacity 
        className="w-full bg-[#FF2D40] p-4 rounded-xl items-center mb-4"
        onPress={() => navigation.goBack()}
      >
        <Text className="text-white font-bold text-lg">Salvar Alterações</Text>
      </TouchableOpacity>
    </View>
  );
}