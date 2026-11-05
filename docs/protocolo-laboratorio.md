# Protocolo de recolha de dados no laboratório

Objectivo: que cada medição possa ser convertida para o contrato de dados (`contrato-de-dados.md`) e que as avarias
fiquem registadas com data e hora. Sem isto não há alvo para a previsão.

## 1. Antes de começar
1. **Código fixo por fibra** (ex.: `L001`, `L002`…). Nunca muda. Escrever na etiqueta e na folha.
2. **Acertar data e hora do OTDR** e usar sempre o mesmo aparelho e a mesma configuração (comprimento de onda,
   largura de pulso, alcance, tempo de média). Se alterar algo, registar quando e o quê.
3. **Definir "falha"** com a orientadora (limiar de perda de um evento, em dB, a partir do orçamento de perda) e
   anotá-lo. O sistema usa hoje 3,0 dB (pressuposto do simulador).
4. Tirar a medição "zero" (fibra intacta) antes de qualquer manipulação.

## 2. Por cada medição
- Guardar o ficheiro **`.sor`** (botão Save/SOR). Nome: `codigo_AAAAMMDD_HHMMSS.sor`. Fotos não servem como dados.
- Exportar também a tabela de eventos (lista) se o aparelho permitir.
- Preencher uma linha em `registo_medicoes_modelo.csv`.

## 3. Por cada intervenção ou avaria
Uma linha em `registo_avarias_modelo.csv` **no momento em que acontece**: fibra, data/hora, tipo, posição, se foi
provocada ou natural, e o que foi feito (ex.: "apertada a curvatura", "reparado").

## 4. Como degradar (o que torna os dados úteis)
- **Gradual, por passos**, medindo a cada passo: apertar uma curvatura, sujar um conector, afastar um conector.
  Idealmente **20 a 50 medições antes de cada falha**, a intervalos regulares.
- **Muitas falhas**: com menos de ~20 falhas, qualquer modelo fica frágil.
- **Fibras de controlo** sem manipulação (medem os falsos alarmes).
- **Casos difíceis de propósito:** evento estável que não piora; degradação reparada antes de falhar; corte súbito
  sem aviso; degrau súbito (escuta).
- **Não apagar** medições repetidas nem "más". O ruído faz parte do problema.
- Anotar a **escala de tempo** (se a degradação for acelerada: minutos em vez de dias).

## 5. Entrega
Pasta com os `.sor`, os dois CSV preenchidos e uma nota com a configuração do OTDR e a definição de falha.
Antes de recolher tudo, enviar **uma fibra com 5 a 10 ficheiros** para validar o importador.
Confirmar por escrito se os dados podem ser usados com ferramentas de IA.
