:- ensure_loaded('recomendador.pl').

% Cuenta cuántos minutos de una reunión puede cubrir una persona.
minutos_disponibles(Persona, Dia, Inicio, Duracion, Minutos) :-
    Ultimo is Inicio + Duracion - 30,
    findall(
        Bloque,
        (   libre(Persona, Dia, Bloque),
            Bloque >= Inicio,
            Bloque =< Ultimo
        ),
        Bloques
    ),
    sort(Bloques, Unicos),
    length(Unicos, Cantidad),
    Minutos is Cantidad * 30.

% Evalúa un horario y clasifica a cada integrante del equipo.
evaluar_horario(Duracion, Dia, Inicio, Cantidad, Completos, Parciales, Ausentes) :-
    equipo(Equipo),
    findall(
        Persona-Minutos,
        (   member(Persona, Equipo),
            minutos_disponibles(Persona, Dia, Inicio, Duracion, Minutos)
        ),
        Asistencia
    ),
    findall(P, member(P-Duracion, Asistencia), Completos),
    findall(P-M, (member(P-M, Asistencia), M > 0, M < Duracion), Parciales),
    findall(P, member(P-0, Asistencia), Ausentes),
    length(Completos, Cantidad).

% Conserva todas las opciones que empatan en el mayor número de asistentes.
mostrar_alternativas(Duracion) :-
    integer(Duracion),
    Duracion > 0,
    0 is Duracion mod 30,
        dias_semana(Dias),
    findall(DiaSemana-Hora,
            (   member(DiaSemana, Dias),
                setof(H, Persona^libre(Persona, DiaSemana, H), Horas),
                member(Hora, Horas)
            ),
            Candidatos),
    findall(
        opcion(N, Dia, Inicio, Completos, Parciales, Ausentes),
        (   member(Dia-Inicio, Candidatos),
            evaluar_horario(Duracion, Dia, Inicio, N, Completos, Parciales, Ausentes),
            N > 0
        ),
        Opciones
    ),
    (   Opciones = []
    ->  writeln('Ningun integrante cubre toda la reunion.')
    ;   findall(N, member(opcion(N, _, _, _, _, _), Opciones), Cantidades),
        max_list(Cantidades, Maximo),
        forall(
            member(opcion(Maximo, Dia, Inicio, C, P, A), Opciones),
            (   Fin is Inicio + Duracion,
                format('Horario recomendado: ~w de ', [Dia]),
                mostrar_hora(Inicio),
                write(' a '),
                mostrar_hora(Fin),
                nl,
                format('Asistencia completa (~d): ~w~n', [Maximo, C]),
                format('Asistencia parcial: ~w~n', [P]),
                format('Ausentes: ~w~n', [A])
            )
        )
    ).