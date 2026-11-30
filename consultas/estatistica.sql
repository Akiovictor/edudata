-- Execute separadamente após python -m src.estatistica.
select * from main.gold_welch order by p_holm;
select * from main.gold_games_howell order by p_games_howell;
select * from main.gold_friedman order by p_holm;
