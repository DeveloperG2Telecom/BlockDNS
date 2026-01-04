# BlockDNS - Teste de Bloqueio de Domínio

Aplicação local desenvolvida em Python com interface gráfica Tkinter para testar o bloqueio de domínios dentro da rede do usuário.

## Características

- ✅ Interface gráfica intuitiva e leve
- ✅ Teste múltiplos domínios simultaneamente
- ✅ Execução totalmente local, sem dependência de nuvem
- ✅ Suporte para Windows, Linux e macOS
- ✅ Validação automática de formato de domínios
- ✅ Resultados visuais claros (Acessível/Bloqueado)
- ✅ Estatísticas de teste

## Requisitos

- Python 3.7 ou superior
- Sistema operacional: Windows, Linux ou macOS

## Instalação

1. Clone ou baixe este repositório
2. Instale as dependências (opcional, apenas para desenvolvimento):

```bash
pip install -r requirements.txt
```

## Uso

### Executar diretamente com Python

```bash
python blockdns_test.py
```

### Criar executável único

Para criar um executável único que não requer Python instalado, você pode usar os scripts de build fornecidos:

**Windows:**
```bash
# Opção 1: Usar o script de build (recomendado)
build.bat

# Opção 2: Manualmente
pip install pyinstaller
python -m PyInstaller --onefile --windowed --name BlockDNS blockdns_test.py
```

**Linux/macOS:**
```bash
# Opção 1: Usar o script de build (recomendado)
chmod +x build.sh
./build.sh

# Opção 2: Manualmente
pip3 install pyinstaller
python3 -m PyInstaller --onefile --windowed --name BlockDNS blockdns_test.py
```

O executável será gerado na pasta `dist/`.

## Como Usar a Aplicação

1. Abra a aplicação (executável ou via Python)
2. Digite ou cole os domínios que deseja testar (um por linha) no campo de texto
3. Clique em "Iniciar Teste"
4. Aguarde os resultados aparecerem na tabela abaixo
5. Verifique o status de cada domínio:
   - **✓ Acessível**: Domínio respondeu ao ping
   - **✗ Bloqueado**: Domínio não respondeu ou está bloqueado

## Exemplos de Domínios

```
google.com
facebook.com
twitter.com
youtube.com
github.com
```

## Notas Técnicas

- A aplicação utiliza o comando `ping` do sistema operacional para testar a conectividade
- O timeout padrão é de 5 segundos por domínio
- Domínios com formato inválido são automaticamente ignorados
- Os testes são executados sequencialmente para evitar sobrecarga da rede

## Licença

Este projeto é de código aberto e pode ser usado livremente.

## Suporte

Para problemas ou sugestões, abra uma issue no repositório do projeto.

