import React, { useState } from 'react';
import { View, Text, TextInput, TouchableOpacity, Alert, ScrollView } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { NativeStackScreenProps } from '@react-navigation/native-stack';
import { RootStackParamList } from '../types/navigation';
// Importe a sua instância de API configurada (ajuste o caminho se necessário, ex: '../services/api')
import api from '../services/api'; 

type Props = NativeStackScreenProps<RootStackParamList, 'Cadastro'>;

const inputClass = 'bg-white text-black px-5 py-5 rounded-xl mb-4 border border-gray-400 w-full text-base';

export default function CadastroScreen({ navigation, route }: Props) {
const tipo = (route.params as { tipo?: 'paciente' | 'medico' } | undefined)?.tipo ?? 'paciente';  const ehMedico = tipo === 'medico';

  // 1. Criar estados para guardar os valores dos inputs
  const [cpf, setCpf] = useState('');
  const [crm, setCrm] = useState('');
  const [nome, setNome] = useState('');
  const [telefone, setTelefone] = useState('');
  const [email, setEmail] = useState('');
  const [senha, setSenha] = useState('');
  const [loading, setLoading] = useState(false);

  // 2. Função que envia os dados para o FastAPI
  const handleCadastrar = async () => {
    // O backend atual ainda não possui rota de cadastro compatível com o formulário de médico.
    if (ehMedico) {
      Alert.alert('Em breve', 'O cadastro de médicos ainda não está conectado ao servidor.');
      return;
    }

    if (!nome || !email || !senha) {
      Alert.alert('Erro', 'Por favor, preencha todos os campos.');
      return;
    }

    try {
      setLoading(true);
      
      // Exemplo enviando para a rota de pacientes (ajuste para /medicos se for o caso)
      await api.post('/pacientes/', {
        nome: nome,
        email: email,
        senha: senha
      });

      Alert.alert('Sucesso', 'Conta criada com sucesso!');
      navigation.navigate('Login');
    } catch (error) {
      console.error(error);
      Alert.alert('Erro', 'Não foi possível realizar o cadastro. Verifique os dados ou a conexão.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <SafeAreaView className="flex-1 bg-white">
      <View className="px-5 pt-3">
        <TouchableOpacity onPress={() => navigation.goBack()} className="flex-row items-center">
          <Text className="text-[#FF2D40] text-lg">◄ Voltar</Text>
        </TouchableOpacity>
      </View>

      <ScrollView
        contentContainerStyle={{ paddingHorizontal: 40, paddingTop: 24, paddingBottom: 32 }}
        keyboardShouldPersistTaps="handled"
        showsVerticalScrollIndicator={false}
      >
        <Text className="text-black text-base text-center mb-6">{ehMedico ? 'Médico' : 'Paciente'}</Text>

        <TextInput
          placeholder="CPF"
          placeholderTextColor="#6b7280"
          value={cpf}
          onChangeText={setCpf}
          keyboardType="numeric"
          className={inputClass}
        />
        {ehMedico && (
          <TextInput
            placeholder="CRM"
            placeholderTextColor="#6b7280"
            value={crm}
            onChangeText={setCrm}
            autoCapitalize="characters"
            className={inputClass}
          />
        )}
        <TextInput
          placeholder="Nome Completo"
          placeholderTextColor="#6b7280"
          value={nome}
          onChangeText={setNome}
          className={inputClass}
        />
        <TextInput
          placeholder="Nº de telefone"
          placeholderTextColor="#6b7280"
          value={telefone}
          onChangeText={setTelefone}
          keyboardType="phone-pad"
          className={inputClass}
        />
        <TextInput
          placeholder="E-mail"
          placeholderTextColor="#6b7280"
          value={email}
          onChangeText={setEmail}
          autoCapitalize="none"
          keyboardType="email-address"
          className={inputClass}
        />
        <TextInput
          placeholder="Senha"
          secureTextEntry
          placeholderTextColor="#6b7280"
          value={senha}
          onChangeText={setSenha}
          className={inputClass}
        />

        <View className="items-center mt-6">
          <TouchableOpacity 
            className={`bg-[#FF2D40] py-4 px-10 rounded-xl items-center ${loading ? 'opacity-50' : ''}`}
            style={{ minWidth: 160 }}
            onPress={handleCadastrar}
            disabled={loading}
          >
            <Text className="text-white font-bold text-lg text-center">
              {loading ? 'Cadastrando...' : 'Concluir\nCadastro'}
            </Text>
          </TouchableOpacity>
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}
