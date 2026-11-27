:- ensure_loaded('logica.pl').

% Reúne los nombres de todos los integrantes, sin repetirlos.
equipo(Integrantes) :-
    setof(Persona, Dia^Bloque^libre(Persona, Dia, Bloque), Integrantes).

% Busca días y horas de inicio en los que todo el equipo
% puede quedarse durante la reunión completa.
reunion_de_equipo(Duracion, Dia, Inicio, Integrantes) :-
    equipo(Integrantes),
    setof(D-H, Persona^libre(Persona, D, H), Candidatos),
    member(Dia-Inicio, Candidatos),
    forall(
        member(Integrante, Integrantes),
        asistencia_completa(Integrante, Dia, Inicio, Duracion)
    ).

% Muestra la hora como 19:00 en lugar de 1140 minutos.
mostrar_hora(Minutos) :-
    Hora is Minutos // 60,
    Minuto is Minutos mod 60,
    format('~d:~|~`0t~d~2+', [Hora, Minuto]).

mostrar_reuniones(Duracion) :-
    forall(
        reunion_de_equipo(Duracion, Dia, Inicio, Integrantes),
        (   Fin is Inicio + Duracion,
            format('Horario recomendado: ~w de ', [Dia]),
            mostrar_hora(Inicio),
            write(' a '),
            mostrar_hora(Fin),
            nl,
            format('Asistencia completa: ~w~n', [Integrantes])
        )
    ).