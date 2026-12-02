:- use_module(library(csv)).
:- dynamic libre/3.

dias_semana([lunes, martes, miércoles, jueves, viernes, sábado, domingo]).

dia_normalizado(miercoles, miércoles) :- !.
dia_normalizado(sabado, sábado) :- !.
dia_normalizado(Dia, Dia).

% Exige dos cifras para la hora y dos para los minutos.
hora_en_minutos(Texto, Total) :-
    atom_chars(Texto, [A, B, ':', C, D]),
    maplist(char_type_digit, [A, B, C, D]),
    number_chars(Hora, [A, B]),
    number_chars(Minutos, [C, D]),
    between(0, 23, Hora),
    memberchk(Minutos, [0, 30]),
    Total is Hora * 60 + Minutos.

char_type_digit(Caracter) :-
    char_type(Caracter, digit).

error_fila(Numero, Mensaje) :-
    format(user_error, 'Fila ~d: ~w~n', [Numero, Mensaje]),
    fail.

registrar_fila(Numero, Fila) :-
    (   Fila = row(NombreCSV, DiaCSV, InicioCSV, FinCSV),
                normalize_space(atom(Nombre), NombreCSV),
        normalize_space(atom(DiaTexto), DiaCSV),
        normalize_space(atom(InicioTexto), InicioCSV),
        normalize_space(atom(FinTexto), FinCSV),
        \+ memberchk('', [Nombre, DiaTexto, InicioTexto, FinTexto])
    ->  true
    ;   error_fila(Numero, 'Se requieren cuatro campos: integrante, dia, inicio y fin.')
    ),
    downcase_atom(Nombre, Persona),
    downcase_atom(DiaTexto, DiaMinuscula),
    dia_normalizado(DiaMinuscula, Dia),
    dias_semana(Dias),
    (   memberchk(Dia, Dias)
    ->  true
    ;   error_fila(Numero, 'El dia de la semana no es valido.')
    ),
    (   hora_en_minutos(InicioTexto, Inicio),
        hora_en_minutos(FinTexto, Fin)
    ->  true
    ;   error_fila(Numero, 'Usa HH:MM, con hora entre 00 y 23 y minutos 00 o 30.')
    ),
    (   Fin > Inicio
    ->  true
    ;   format(user_error,
               'Fila ~d: la hora de fin (~w) debe ser posterior al inicio (~w).~n',
               [Numero, FinTexto, InicioTexto]),
        fail
    ),
    Ultimo is (Fin - Inicio) // 30 - 1,
    forall(
        between(0, Ultimo, Indice),
        (   Bloque is Inicio + 30 * Indice,
            assertz(libre(Persona, Dia, Bloque))
        )
    ).

cargar_horarios(Archivo) :-
    csv_read_file(Archivo, Registros,
                  [separator(44), convert(false), match_arity(false)]),
    (   Registros = [row(integrante, dia, inicio, fin)|Filas]
    ->  true
    ;   error_fila(1, 'El encabezado debe ser: integrante,dia,inicio,fin.')
    ),
    transaction((
        retractall(libre(_, _, _)),
        forall(
            nth1(Posicion, Filas, Fila),
            (   Numero is Posicion + 1,
                registrar_fila(Numero, Fila)
            )
        )
    )).

asistencia_completa(Persona, Dia, Inicio, Duracion) :-
    Duracion > 0,
    0 is Duracion mod 30,
    libre(Persona, Dia, Inicio),
    (   Duracion =:= 30
    ->  true
    ;   Siguiente is Inicio + 30,
        Restante is Duracion - 30,
        asistencia_completa(Persona, Dia, Siguiente, Restante)
    ).