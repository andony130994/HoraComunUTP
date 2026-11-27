:- ensure_loaded('alternativas.pl').
:- use_module(library(readutil)).

pedir_duracion(Duracion) :-
    write('Duracion de la reunion en minutos: '),
    flush_output,
    read_line_to_string(user_input, Entrada),
    Entrada \== end_of_file,
    normalize_space(string(Texto), Entrada),
    (   number_string(Numero, Texto),
        integer(Numero),
        Numero > 0,
        0 is Numero mod 30
    ->  Duracion = Numero
    ;   writeln('La duracion debe ser un multiplo positivo de 30 minutos.'),
        pedir_duracion(Duracion)
    ).

iniciar :-
    cargar_horarios('disponibilidad.csv'),
    pedir_duracion(Duracion),
    mostrar_alternativas(Duracion).