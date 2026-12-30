<?php

/*

Opertore Ternario: $tipologia = ($altezza >= 180) ? 'alto' : 'normale';
Operatore Ternario abbreviato: $messaggio = "Ciao " . ( $username ? $username : 'utente' );
Operatore Ternario concatenato: $patente = ($eta >= 18) ? ($esame_superato ? true : false) : false;

*/
$nome = "Simone";
echo "Il mio nome è " . $nome;
function stampa_nome($nome) {
    echo "<strong>Ciao $nome  </strong>";
}
stampa_nome($nome);
?>
