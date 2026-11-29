import React, { useState } from 'react';
import {
  View,
  Text,
  TouchableOpacity,
  Image,
  Alert,
} from 'react-native';
import * as ImagePicker from 'expo-image-picker';

export default function CameraDocumento() {
  const [fotoUri, setFotoUri] = useState<string | null>(null);

  const abrirCamera = async () => {
    try {
      const permissao =
        await ImagePicker.requestCameraPermissionsAsync();

      if (!permissao.granted) {
        Alert.alert(
          'Permissão necessária',
          'Precisamos da permissão da câmera para fotografar documentos.'
        );
        return;
      }

      const resultado = await ImagePicker.launchCameraAsync({
        mediaTypes: ['images'],
        allowsEditing: true,
        quality: 0.8,
      });

      if (!resultado.canceled && resultado.assets.length > 0) {
        setFotoUri(resultado.assets[0].uri);
      }
    } catch (error) {
      console.error('Erro ao abrir câmera:', error);
      Alert.alert('Erro', 'Não foi possível abrir a câmera.');
    }
  };

  return (
    <View>
      <TouchableOpacity
        onPress={abrirCamera}
        className="bg-blue-600 p-4 rounded-xl mb-4 items-center"
      >
        <Text className="text-white font-bold text-base">
          📷 Fotografar documento
        </Text>
      </TouchableOpacity>

      {fotoUri && (
        <View className="bg-slate-800 p-3 rounded-xl mb-4 border border-slate-700">
          <Text className="text-white font-bold mb-2">
            Foto capturada
          </Text>

          <Image
            source={{ uri: fotoUri }}
            className="w-full h-64 rounded-lg"
            resizeMode="contain"
          />

          <View className="flex-row mt-3 gap-2">
            <TouchableOpacity
              onPress={abrirCamera}
              className="flex-1 bg-blue-600 p-3 rounded-lg items-center"
            >
              <Text className="text-white font-semibold">
                Tirar outra foto
              </Text>
            </TouchableOpacity>

            <TouchableOpacity
              onPress={() => setFotoUri(null)}
              className="flex-1 bg-slate-700 p-3 rounded-lg items-center"
            >
              <Text className="text-white font-semibold">
                Remover foto
              </Text>
            </TouchableOpacity>
          </View>
        </View>
      )}
    </View>
  );
}