
import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  TextInput,
  FlatList,
  TouchableOpacity,
  ActivityIndicator,
  Alert,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { NativeStackScreenProps } from '@react-navigation/native-stack';
import { RootStackParamList } from '../types/navigation';
import { API_URL } from '../services/api';
import * as Notifications from 'expo-notifications';
import {
  BellIcon,
  DocumentIcon,
  PersonIcon,
  SearchIcon,
  COR_PRIMARIA,
} from '../components/Icons';

// Configuração de exibição das notificações
Notifications.setNotificationHandler({
  handleNotification: async () => ({
    shouldShowBanner: true,
    shouldShowList: true,
    shouldPlaySound: true,
    shouldSetBadge: false,
  }),
});

type Props = NativeStackScreenProps<RootStackParamList, 'Home'>;

export default function HomeScreen({ navigation }: Props) {
  const [medicos, setMedicos] = useState<any[]>([]);
  const [busca, setBusca] = useState('');
  const [carregando, setCarregando] = useState(true);

  // Testar notificação local
  const testarNotificacao = async () => {
    try {
      const { status: statusAtual } =
        await Notifications.getPermissionsAsync();

      let statusFinal = statusAtual;

      if (statusAtual !== 'granted') {
        const permissao =
          await Notifications.requestPermissionsAsync();

        statusFinal = permissao.status;
      }

      if (statusFinal !== 'granted') {
        Alert.alert(
          'Permissão necessária',
          'Permita notificações nas configurações do celular para continuar.'
        );
        return;
      }

      await Notifications.scheduleNotificationAsync({
        content: {
          title: 'MedConsu 🩺',
          body: 'Notificação de teste enviada com sucesso!',
          sound: true,
        },
        trigger: {
          type: Notifications.SchedulableTriggerInputTypes.TIME_INTERVAL,
          seconds: 2,
        },
      });

      Alert.alert(
        'Notificação agendada',
        'A notificação deverá aparecer em 2 segundos.'
      );
    } catch (error: any) {
      console.error('Erro ao enviar notificação:', error);

      Alert.alert(
        'Erro ao agendar',
        error?.message || String(error)
      );
    }
  };

  // Buscar médicos no backend
  const carregarMedicos = async (termo = '') => {
    try {
      setCarregando(true);

      const url = termo
        ? `${API_URL}/medicos?busca=${encodeURIComponent(termo)}`
        : `${API_URL}/medicos`;

      const response = await fetch(url);
      const dados = await response.json();

      setMedicos(dados);
    } catch (error) {
      console.error('Erro ao buscar médicos:', error);
    } finally {
      setCarregando(false);
    }
  };

  useEffect(() => {
    const buscarDados = async () => {
      await carregarMedicos();
    };

    buscarDados();
  }, []);

  // Buscar médicos por texto
  const handleBusca = (texto: string) => {
    setBusca(texto);
    carregarMedicos(texto);
  };

  const totalNotificacoes = 0;

  return (
    <SafeAreaView className="flex-1 bg-white">
      <View className="flex-1 px-4 pt-3">
        {/* Cabeçalho */}
        <View className="flex-row justify-between items-center mb-5">
          <TouchableOpacity
            className="flex-row items-center"
            onPress={() =>
              navigation.navigate('EditarPerfil', {
                usuarioId: '123',
              })
            }
          >
            <PersonIcon size={34} />
            <Text className="text-black text-base ml-3">
              Olá, Paciente
            </Text>
          </TouchableOpacity>

          <View className="flex-row items-center">
            <Text className="text-black text-sm mr-2">
              {totalNotificacoes}
            </Text>
            <BellIcon size={28} />
          </View>
        </View>

        {/* Campo de busca */}
        <View className="flex-row items-center bg-white rounded-xl border border-gray-400 px-4 mb-1">
          <SearchIcon size={22} color="#6b7280" />
          <TextInput
            value={busca}
            onChangeText={handleBusca}
            placeholder="Buscar médico por nome, especialidade..."
            placeholderTextColor="#9ca3af"
            className="flex-1 text-black py-4 ml-3"
          />
        </View>

        <Text className="text-gray-500 text-xs italic mb-3">
          Médicos
        </Text>

        {/* Teste de notificações */}
        <TouchableOpacity
          className="bg-emerald-600 p-3 rounded-xl mb-3 items-center"
          onPress={testarNotificacao}
        >
          <Text className="text-white font-bold">
            🔔 Testar notificação
          </Text>
        </TouchableOpacity>

        {/* Lista de médicos */}
        {carregando ? (
          <ActivityIndicator
            size="large"
            color={COR_PRIMARIA}
            className="mt-8"
          />
        ) : (
          <FlatList
            data={medicos}
            keyExtractor={(item) => String(item.id)}
            showsVerticalScrollIndicator={false}
            contentContainerStyle={{ paddingBottom: 110 }}
            ListEmptyComponent={
              <Text className="text-gray-500 text-center mt-8">
                Nenhum médico encontrado.
              </Text>
            }
            renderItem={({ item }) => (
              <TouchableOpacity
                className="bg-white p-4 rounded-2xl mb-4 shadow-md flex-row items-center"
                style={{ elevation: 4 }}
                onPress={() =>
                  navigation.navigate('PerfilMedico', {
                    medico: item,
                  })
                }
              >
                <View className="mr-4">
                  <PersonIcon size={52} />
                </View>

                <View className="flex-1">
                  <Text className="text-black text-base underline">
                    {item.nome}
                  </Text>

                  <Text className="text-black font-bold text-base mt-1">
                    {item.especialidade}
                  </Text>

                  <Text className="text-black text-sm italic mt-1">
                    {item.instituicao}
                  </Text>

                  <Text className="text-black text-[10px] italic mt-2">
                    CRM: {item.crm}
                  </Text>
                </View>
              </TouchableOpacity>
            )}
          />
        )}
      </View>

      {/* Navegação inferior */}
      <View
        className="absolute bottom-6 self-center flex-row bg-white rounded-2xl px-5 py-3 shadow-lg"
        style={{ elevation: 8 }}
      >
        <View className="w-16 h-12 rounded-xl bg-[#FF2D40] items-center justify-center mr-4">
          <SearchIcon size={26} color="#ffffff" />
        </View>

        <TouchableOpacity
          className="w-16 h-12 rounded-xl border border-black items-center justify-center"
          onPress={() => navigation.navigate('Documentos')}
        >
          <DocumentIcon size={26} />
        </TouchableOpacity>
      </View>
    </SafeAreaView>
  );
}
