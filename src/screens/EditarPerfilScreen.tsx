import React, { useState } from 'react';
import {
  View,
  Text,
  TextInput,
  TouchableOpacity,
  Image,
  Alert,
} from 'react-native';

import { NativeStackScreenProps } from '@react-navigation/native-stack';
import { RootStackParamList } from '../types/navigation';
import * as ImagePicker from 'expo-image-picker';

type Props = NativeStackScreenProps<RootStackParamList, 'EditarPerfil'>;

export default function EditarPerfilScreen({ navigation }: Props) {
  const [imagem, setImagem] = useState<string | null>(null);

  // Escolher imagem da galeria
  const abrirGaleria = async () => {
    const permissao =
      await ImagePicker.requestMediaLibraryPermissionsAsync();

    if (!permissao.granted) {
      Alert.alert(
        'Permissão necessária',
        'Precisamos acessar sua galeria para escolher uma foto.',
      );
      return;
    }

    const resultado = await ImagePicker.launchImageLibraryAsync({
      mediaTypes: ['images'],
      allowsEditing: true,
      aspect: [1, 1],
      quality: 1,
    });

    if (!resultado.canceled) {
      setImagem(resultado.assets[0].uri);
    }
  };

  // Tirar foto com a câmera
  const abrirCamera = async () => {
    const permissao = await ImagePicker.requestCameraPermissionsAsync();

    if (!permissao.granted) {
      Alert.alert(
        'Permissão necessária',
        'Precisamos acessar sua câmera para tirar uma foto.',
      );
      return;
    }

    const resultado = await ImagePicker.launchCameraAsync({
      allowsEditing: true,
      aspect: [1, 1],
      quality: 1,
    });

    if (!resultado.canceled) {
      setImagem(resultado.assets[0].uri);
    }
  };

  return (
    <View className="flex-1 justify-center items-center bg-white px-6">
      <Text className="text-black text-2xl font-bold mb-6">
        Editar Perfil
      </Text>

      {/* Foto do usuário */}
      {imagem ? (
        <Image
          source={{ uri: imagem }}
          className="w-32 h-32 rounded-full mb-4"
        />
      ) : (
        <View className="w-32 h-32 bg-gray-100 border border-gray-300 rounded-full items-center justify-center mb-4">
          <Text className="text-gray-500 text-4xl">👤</Text>
        </View>
      )}

      {/* Botão para abrir a câmera */}
      <TouchableOpacity
        className="w-full bg-[#FF2D40] p-4 rounded-xl items-center mb-3"
        onPress={abrirCamera}
      >
        <Text className="text-white font-bold">
          📷 Tirar foto
        </Text>
      </TouchableOpacity>

      {/* Botão para abrir a galeria */}
      <TouchableOpacity
        className="w-full bg-white border border-gray-400 p-4 rounded-xl items-center mb-6"
        onPress={abrirGaleria}
      >
        <Text className="text-[#FF2D40] font-bold">
          🖼️ Escolher da galeria
        </Text>
      </TouchableOpacity>

      <TextInput
        defaultValue="Nome Usuário"
        placeholderTextColor="#6b7280"
        className="bg-white text-black p-4 rounded-xl mb-4 border border-gray-400 w-full"
      />

      {/* Salvar alterações */}
      <TouchableOpacity
        className="w-full bg-[#FF2D40] p-4 rounded-xl items-center mb-4"
        onPress={() => navigation.goBack()}
      >
        <Text className="text-white font-bold text-lg">
          Salvar Alterações
        </Text>
      </TouchableOpacity>
    </View>
  );
}