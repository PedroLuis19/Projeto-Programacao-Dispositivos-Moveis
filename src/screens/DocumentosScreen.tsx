
import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  TouchableOpacity,
  ScrollView,
  ActivityIndicator,
  Image,
  Alert,
} from 'react-native';
import { NativeStackScreenProps } from '@react-navigation/native-stack';
import * as ImagePicker from 'expo-image-picker';
import { RootStackParamList, TipoDocumento } from '../types/navigation';
import { API_URL } from '../services/api';

type Props = NativeStackScreenProps<RootStackParamList, 'Documentos'>;

interface DocumentoBackend {
  id: number;
  id_paciente: number;
  id_medico: number;
  tipo: string;
  conteudo_txt: string;
}

interface GrupoMedico {
  especialidade: string;
  crm: string;
  documentos: DocumentoBackend[];
}

export default function DocumentosScreen({ navigation }: Props) {
  const [documentos, setDocumentos] = useState<DocumentoBackend[]>([]);
  const [filtroTipo, setFiltroTipo] = useState<'Todos' | TipoDocumento>('Todos');
  const [carregando, setCarregando] = useState(true);
  const [fotoUri, setFotoUri] = useState<string | null>(null);

  const carregarDocumentos = async () => {
    try {
      setCarregando(true);
      const response = await fetch(`${API_URL}/documentos?id_paciente=1`);
      const dados = await response.json();
      setDocumentos(dados);
    } catch (error) {
      console.error('Erro ao carregar documentos:', error);
    } finally {
      setCarregando(false);
    }
  };

  useEffect(() => {
    carregarDocumentos();
  }, []);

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

  const documentosFiltrados = documentos.filter(
    (doc) => filtroTipo === 'Todos' || doc.tipo === filtroTipo
  );

  const documentosPorMedico = documentosFiltrados.reduce<
    Record<string, GrupoMedico>
  >((acc, doc) => {
    const medicoNome = `Médico ID ${doc.id_medico}`;

    if (!acc[medicoNome]) {
      acc[medicoNome] = {
        especialidade: 'Atendimento Geral',
        crm: `CRM ${doc.id_medico}`,
        documentos: [],
      };
    }

    acc[medicoNome].documentos.push(doc);
    return acc;
  }, {});

  const getBadgeStyle = (tipo: string) => {
    switch (tipo) {
      case 'Receita':
        return 'bg-green-50 text-green-700 border-green-300';
      case 'Laudo':
        return 'bg-red-50 text-[#FF2D40] border-red-300';
      default:
        return 'bg-amber-50 text-amber-700 border-amber-300';
    }
  };

  return (
    <View className="flex-1 bg-white px-4 pt-4">

      {/* BOTÃO DA CÂMERA */}
      <TouchableOpacity
        onPress={abrirCamera}
        className="bg-[#FF2D40] p-4 rounded-xl mb-4 items-center"
      >
        <Text className="text-white font-bold text-base">
          📷 Fotografar documento
        </Text>
      </TouchableOpacity>

      {/* PRÉ-VISUALIZAÇÃO DA FOTO */}
      {fotoUri && (
        <View className="bg-white p-3 rounded-xl mb-4 border border-gray-300">
          <Text className="text-black font-bold mb-2">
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
              className="flex-1 bg-[#FF2D40] p-3 rounded-lg items-center"
            >
              <Text className="text-white font-semibold">
                Tirar outra foto
              </Text>
            </TouchableOpacity>

            <TouchableOpacity
              onPress={() => setFotoUri(null)}
              className="flex-1 bg-gray-500 p-3 rounded-lg items-center"
            >
              <Text className="text-white font-semibold">
                Remover foto
              </Text>
            </TouchableOpacity>
          </View>
        </View>
      )}

      {/* FILTROS */}
      <View className="flex-row mb-6 bg-white p-1.5 rounded-xl border border-gray-300 justify-between">
        {(['Todos', 'Receita', 'Laudo', 'Recomendacao'] as const).map((tipo) => (
          <TouchableOpacity
            key={tipo}
            onPress={() => setFiltroTipo(tipo)}
            className={`px-3 py-2 rounded-lg ${
              filtroTipo === tipo ? 'bg-[#FF2D40]' : 'bg-transparent'
            }`}
          >
            <Text
              className={`text-xs font-semibold ${
                filtroTipo === tipo ? 'text-white' : 'text-gray-600'
              }`}
            >
              {tipo === 'Recomendacao'
                ? 'Recomendações'
                : tipo === 'Receita'
                  ? 'Receitas'
                  : tipo}
            </Text>
          </TouchableOpacity>
        ))}
      </View>

      {/* DOCUMENTOS */}
      {carregando ? (
        <ActivityIndicator
          size="large"
          color="#FF2D40"
          className="mt-8"
        />
      ) : (
        <ScrollView
          className="flex-1"
          showsVerticalScrollIndicator={false}
        >
          {Object.keys(documentosPorMedico).length === 0 ? (
            <Text className="text-gray-500 text-center mt-8">
              Nenhum documento cadastrado no banco.
            </Text>
          ) : (
            Object.entries(documentosPorMedico).map(
              ([medicoNome, grupo]: [string, GrupoMedico]) => (
                <View
                  key={medicoNome}
                  className="mb-6 bg-white p-4 rounded-2xl shadow-md"
                >
                  <View className="flex-row items-center border-b border-gray-200 pb-3 mb-3">
                    <View className="w-10 h-10 bg-red-100 rounded-full items-center justify-center mr-3">
                      <Text className="text-[#FF2D40] font-bold">
                        {medicoNome.charAt(0)}
                      </Text>
                    </View>

                    <View>
                      <Text className="text-black font-bold text-base">
                        {medicoNome}
                      </Text>
                      <Text className="text-gray-600 text-xs italic">
                        {grupo.especialidade} • {grupo.crm}
                      </Text>
                    </View>
                  </View>

                  {grupo.documentos.map((doc: DocumentoBackend) => (
                    <View
                      key={doc.id}
                      className="bg-white p-4 rounded-xl mb-2.5 border border-gray-300"
                    >
                      <View className="flex-row justify-between items-start mb-2">
                        <Text className="text-black font-semibold text-base flex-1 mr-2">
                          {doc.tipo}: Registro #{doc.id}
                        </Text>

                        <View
                          className={`px-2 py-0.5 rounded-md border ${getBadgeStyle(doc.tipo)}`}
                        >
                          <Text className="text-xs font-bold">
                            {doc.tipo}
                          </Text>
                        </View>
                      </View>

                      <Text className="text-gray-700 text-xs mb-2 leading-relaxed">
                        {doc.conteudo_txt}
                      </Text>
                    </View>
                  ))}
                </View>
              )
            )
          )}
        </ScrollView>
      )}
    </View>
  );
}
