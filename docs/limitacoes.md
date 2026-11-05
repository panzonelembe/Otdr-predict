# Limitações do dataset sintético e do sistema (devem constar na tese)

1. **Os dados são simulados.** Os resultados provam que o método funciona num cenário controlado; NÃO representam
   o desempenho numa rede real.
2. **Os padrões de degradação são pressupostos** (ver `backend/ml/simulator/params.py`): perdas de conectores/emendas,
   duração da degradação (20–90 dias), limiar de falha (3 dB num evento), comprimento de onda de 1650 nm (o laboratório
   mede a 1550 nm) e os 8 cenários com as suas proporções. A IA aprende essas regras. Devem ser revistas com a
   Eng. Alda e calibradas com medições reais.
3. **O rótulo e as regras usam a mesma variável.** O alvo (falha em H dias) é definido pela perda do pior evento
   (`max_event_loss_db`) a atingir o limite, e a referência por regras olha para essa mesma variável. Por isso a IA
   tem pouco a ganhar por construção; o ganho possível está na antecedência e nos padrões que as regras não vêem.
   A importância das características confirma-o (perda actual e diferença face à referência dominam).
4. **O dataset público (OTDR_data.csv) não permitiu derivar curvas de degradação**: dentro de cada classe, perda e
   reflectância são praticamente constantes. Serve para diagnóstico (classificar o evento), não para calibrar a previsão.
5. **Falhas imprevisíveis incluídas de propósito** (cenário `sudden_cut`, 8% das fibras): cortes sem sinais prévios.
   Limitam o recall máximo possível (cerca de 75% das falhas observadas são previsíveis).
6. **Casos difíceis incluídos de propósito**: eventos estáveis e degradações reparadas que NÃO falham, para medir
   falsos alarmes.
7. **Taxa de falhas alta para treino.** 56 das 200 fibras (28%) falham dentro da janela observada de 180 dias; outras
   14 têm falha planeada depois dela (70 no total, 35%). Numa rede real a taxa é muito menor.
8. **Efeitos simplificados**: ruído gaussiano, sazonalidade sinusoidal, 1 medição/dia, uma anomalia por fibra, e um
   efeito de largura de pulso introduzido de propósito (que a IA aproveita).
9. **Avaliação.** Resultados com divisão por fibra são mais favoráveis do que com divisão por fibra e data; a segunda
   é a referência para a tese. As divisões repetidas partilham fibras, logo os intervalos de confiança são indicativos.
   A precisão por medição subestima o desempenho de avisos antecipados (ver `ml-pipeline.md`).
10. **Probabilidades.** Com `method = rules`, o `score` não é uma probabilidade. Com `ml_model` é uma probabilidade
    calibrada (regressão isotónica) sobre dados simulados; deve ser recalibrada com dados reais.
11. **Dados reais:** a importação (`.sor`), o registo de avarias e a definição de falha a partir do orçamento de perda
    ainda não existem. O sistema não tem autenticação, obrigatória antes de usar dados confidenciais.
