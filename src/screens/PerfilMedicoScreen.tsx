import React, { useState } from 'react';
import { View, Text, TouchableOpacity, ScrollView, Alert } from 'react-native';
import { NativeStackScreenProps } from '@react-navigation/native-stack';
import { RootStackParamList } from '../types/navigation';
import { PersonIcon } from '../components/Icons';

type Props = NativeStackScreenProps<RootStackParamList, 'PerfilMedico'>;

export default function PerfilMedicoScreen({ route, navigation }: Props) {
  // Extrai os dados do médico passados via navegação
  const { medico } = route.params;
  const [solicitado, setSolicitado] = useState(false);

  const handleSolicitarConsulta = () => {
    setSolicitado(true);
    Alert.alert('Solicitação Enviada', `Sua solicitação foi enviada para ${medico.nome}.`);
  };

  return (
    <ScrollView className="flex-1 bg-white px-4 pt-4">
      {/* Card Principal de Perfil */}
      <View className="bg-white p-6 rounded-2xl shadow-md items-center mb-6">
        <View className="mb-4">
          <PersonIcon size={72} />
        </View>

        <Text className="text-black text-xl underline text-center">{medico.nome}</Text>
        <Text className="text-black font-bold text-base mt-2">{medico.especialidade}</Text>
        <Text className="text-gray-600 text-xs italic mt-2">CRM: {medico.crm}</Text>
      </View>

      {/* Informações de Instituição e Contato */}
      <View className="bg-white p-5 rounded-2xl shadow-md mb-6">
        <Text className="text-black font-bold text-lg mb-3">Informações de Atendimento</Text>
        
        <View className="mb-3">
          <Text className="text-gray-500 text-xs uppercase">Instituição / Local</Text>
          <Text className="text-black font-medium text-base">{medico.instituicao}</Text>
        </View>

        {medico.email && (
          <View className="mb-3">
            <Text className="text-gray-500 text-xs uppercase">E-mail</Text>
            <Text className="text-black font-medium text-base">{medico.email}</Text>
          </View>
        )}

        <View>
          <Text className="text-gray-500 text-xs uppercase">Sobre o Profissional</Text>
          <Text className="text-gray-700 font-normal text-sm mt-1">
            {medico.sobre || 'Médico credenciado no sistema para atendimento presencial e telemedicina.'}
          </Text>
        </View>
      </View>

      {/* Botão de Solicitação de Consulta */}
      <TouchableOpacity
        className={`w-full p-4 rounded-xl items-center mb-8 ${
          solicitado ? 'bg-green-600' : 'bg-[#FF2D40]'
        }`}
        onPress={handleSolicitarConsulta}
        disabled={solicitado}
      >
        <Text className="text-white font-bold text-lg">
          {solicitado ? 'Solicitação Enviada ✓' : 'Solicitar Consulta'}
        </Text>
      </TouchableOpacity>
    </ScrollView>
  );
}