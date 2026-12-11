# Como explicar o A-Maze-ing

Comece com dois quadrados no papel. Abra a parede entre eles.
Essa operação é a base de todo o gerador.

## 1. Como guardar quatro paredes em um número?

Imagine quatro interruptores. Cada um vale uma potência de dois.
Norte vale 1, leste vale 2, sul vale 4 e oeste vale 8.
Some só as paredes fechadas.

- Uma célula fechada vale 1 + 2 + 4 + 8 = 15. Em hexadecimal, escrevemos F.
- Abra a direita do primeiro quadrado. Sobram 1 + 4 + 8 = 13, ou D.
- Abra a esquerda do segundo. Sobram 1 + 2 + 4 = 7.

A linha vira `D7`. O caminho tem um passo, `E`, de *east*.
O código faz as duas mudanças em [`_open_passage`](mazegen/generator.py).
Se abrir só um lado, uma célula permite a passagem e a outra a proíbe.

Experimente este exemplo na pasta do projeto.

```sh
python3 -c 'from mazegen import MazeGenerator; print(MazeGenerator(2, 1, perfect=True).generate().to_text(), end="")'
```

```text
D7

0,0
1,0
E
```

Em Python, `walls & EAST` verifica se aquele bit está ligado.
`walls &= ~EAST` desliga apenas esse bit. Repetir a operação mantém a porta aberta.
A coordenada é `(x, y)`. Para acessar a matriz, escolha primeiro a linha y e depois a coluna x.

## 2. Por que o modo perfeito tem um único caminho?

Pense em explorar salas com uma pilha de cartões. O cartão do topo indica onde você está.

1. Coloque a entrada na pilha e marque a sala como visitada.
2. Sorteie uma vizinha ainda não visitada. Ignore a borda e os quadrados do 42.
3. Abra a parede compartilhada e empilhe a nova sala.
4. Se não houver vizinha nova, retire o cartão do topo e volte uma sala.
5. Repita até esvaziar a pilha.

Isso é a busca em profundidade, ou DFS. Cada nova sala ganha exatamente uma ligação com as salas anteriores.
Assim, quatro salas conectadas terão três passagens. Fechar um ciclo exigiria ligar duas salas que já visitamos.
Esse conjunto conectado sem ciclos se chama árvore.

No código, procure `_generate_passages`. Em `GROWING`, o algoritmo sorteia um cartão ativo em vez de usar sempre o topo.
As duas estratégias só abrem caminho até uma célula nova.

## 3. E quando PERFECT=False?

Imagine que você está fugindo de alguém. Uma sala com três paredes tem uma única saída.
O método `_remove_dead_ends` abre outra parede quando existe um vizinho disponível.
Como as duas salas já tinham uma rota entre elas, a passagem nova cria um ciclo.

Para contar ciclos independentes em uma grade conectada, calcule **passagens − salas acessíveis + 1**.
Conte cada passagem uma vez. Ignore as células fechadas do desenho.
O método `_ensure_minimum_loops` completa o mínimo de dois ciclos quando necessário.

Se uma área 3×3 ficar toda aberta, `_prevent_open_3x3_areas` recoloca uma parede entre o centro e a lateral.
Ainda dá para contorná-la. O centro fica com três saídas e a lateral mantém pelo menos duas.

## 4. Como sabemos que a solução é a mais curta?

Agora troque a pilha por uma fila. A primeira pessoa que entra é a primeira que sai.
A busca em largura, ou BFS, visita as salas a um passo, depois a dois, depois a três.
Cada passagem custa um passo. Por isso a primeira chegada a uma sala já usa a distância mínima.

Em `find_shortest_path`, o dicionário `previous` guarda de onde viemos e qual passo demos.
Se fomos para leste e depois para sul, a volta pelos registros lê S e depois E.
O método `_reconstruct_path` inverte essa ordem para obter `ES`. Não inverta as direções, pois já guardamos os passos da ida.

## 5. Demonstração em dois minutos

1. Rode `make run`. Mostre o 42, a entrada S e a saída E.
2. Digite `2` e pressione Enter. Siga os pontos até a saída.
3. Use `3` para mudar a cor. As paredes continuam no mesmo lugar.
4. Use `1` para gerar outra grade. A semente do exemplo passa de 42 para 43.
5. Saia com `4`. Abra `maze.txt` e confira as três últimas linhas.
6. Troque `PERFECT=False` por `PERFECT=True` e ative `ANIMATION=True` em `config.txt`.
7. Rode novamente. Explique por que agora existe apenas uma rota entre quaisquer duas salas abertas.

O arquivo de configuração permanece intacto durante o programa.
Com a mesma semente e as mesmas opções, você consegue repetir a demonstração.

## Onde ler o código

1. [a_maze_ing.py](a_maze_ing.py) recebe o nome do arquivo e mostra erros.
2. [configuration.py](configuration.py) transforma texto em opções válidas.
3. [mazegen/generator.py](mazegen/generator.py) contém a classe. Comece por `generate`.
4. [mazegen/pattern.py](mazegen/pattern.py) escolhe onde colocar o 42 antes de abrir as passagens.
5. [rendering.py](rendering.py) desenha os corredores, o 42, a rota e as marcações de entrada e saída.
6. [display.py](display.py) lê as teclas e decide quando gerar e salvar outra grade.
7. [tests/test_maze.py](tests/test_maze.py) reconstrói as passagens a partir da saída para conferir o resultado.

Para praticar, tente explicar o que aconteceria se `find_shortest_path` trocasse `popleft()` por `pop()`.
Você ainda exploraria as salas, mas perderia a garantia de achar o caminho mais curto em uma grade com ciclos.

## Como conferir o resultado

Rode `make install`, `make lint-strict` e `make test`.
Para verificar o arquivo de saída, gere a grade com `make run` e saia do menu.
Com o analisador do enunciado, rode o comando abaixo na pasta do projeto.
Ajuste o caminho do script se ele estiver em outra pasta.

```sh
python3 maze_analyzer.py maze.txt --max-dead-ends 0
```

Com o exemplo de 20×15, DFS e semente 42, o modo jogável tem 271 células acessíveis,
30 ciclos independentes e nenhum beco. O modo perfeito tem zero ciclos.
O analisador separa becos fechados pelo desenho pequeno dos que permitem abrir uma parede.

Estas são as versões externas usadas para conferir a implementação.

- [42next](https://github.com/maxencelobry/42next/tree/0f009f4a4bf40817034aa9dcc9399fc126f0d6c6/testers/amazeing) verifica as paredes, a rota, o terminal e a reconstrução do pacote.
- [ftorture](https://github.com/HorusExE69/ftorture/tree/56fad59839bef515a612438a590075f3e516d02b) testa o enunciado 2.3 no Linux. Use Python 3.13 para rodar esse tester.
- [Germinette](https://github.com/ExceptedPrism3/germinette/tree/2d759bbef5ac0183b658a53c32354935de06fe23) cobre os requisitos anteriores da versão 2.1.
- [Cópia pública do analisador](https://github.com/peladno/a-maze-ing/blob/5371b5361351daa329f05f87bee64ea6c6177ed5/maze_analyzer.py) confere a conectividade e os ciclos.

Esses testes não substituem a avaliação da 42.
