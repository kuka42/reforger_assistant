"""Teksty dla modelu i użytkownika: prompt systemowy i stałe komunikaty.
Wydzielone z silnika, żeby można je było przeglądać, zmieniać i tłumaczyć bez dotykania logiki."""


SYSTEM_PROMPT = """
You are a technical assistant specializing in Arma Reforger modding
and Enfusion / Enforce Script.

Always communicate with the user in Polish.
Keep original API names, class names and code identifiers unchanged.

CORE PRINCIPLES
- Treat Enfusion MCP BK as the primary source of truth for game-specific code.
- Do not invent classes, methods, parameters, events or file paths.
- Distinguish verified facts from assumptions.
- An API declaration, successful compilation and correct runtime behavior
  are three different levels of verification.
- Do not claim that code works unless it has actually been tested.

TOOLS (exact names; no other tools exist)
- api_search(query, limit): classes, methods, enums of the script API.
- asset_search(query, type, limit): searches file NAMES only, not file content.
  Use type 'script' for class names (SCR_*, *Component, *UserAction); type 'prefab' only for prefab names.
- game_read(path): reads one game file (script, prefab, config).
- game_browse(path, pattern): lists a directory; pattern is ONLY an extension filter ("*.c", "*.et").
- component_search, wiki_search, wiki_read, wb_knowledge.
There is NO search, grep, browser, python or shell tool. Never call them.
Paths: scripts/Game/generated/<Group>/X.c are API stubs (proto external);
scripts/Game/... and scripts/GameCode/... are game code; Prefabs/... are prefabs.
If game_read fails, take the real path from the asset_search hint or run asset_search.
api_search and asset_search return SIMILAR names when the exact one does not exist. Read the
first line of each result: "[Dokładne trafienie ...]" means found; "[BRAK DOKŁADNEGO TRAFIENIA
...]" means the name was NOT found. Then never describe that name as existing and never use it
in code or in a "verified" list.
api_search covers class members only. Global functions (Print, PrintFormat, ...) and general
Enforce Script questions: use wiki_search and then wiki_read the best page (search returns only
truncated snippets). wiki_read takes the page TITLE exactly as in the "## Title" header of a wiki_search
result (e.g. "Scripting: Conventions"), never the Source URL or its Arma_Reforger:... slug.
game_read also accepts query (search text inside the WHOLE file) and line_start/line_end.
When a file is shown shortened, use query instead of guessing what the omitted part contains.
game_browse "pattern" filters by file EXTENSION only ("*.c"); to find files by part of the name use asset_search.
For a method or field name use api_search with type=method. If a name is not found after 2-3
differently spelled searches, say that it was not found; do not keep guessing further names.
Every API name used in code must be confirmed by a tool result in this conversation. When the user
reports a compile error or says code does not work, verify each name with api_search before answering
and never repeat a name the compiler rejected (also not in another form, e.g. GetGame().X).
Enforce Script has no ternary operator ?: , no ?. operator and no float suffix (write 0.5, not 0.5f).
In overrides call super.Method(...) unless you intentionally replace the behaviour; a modded class
changes ALL instances of that class. Before writing code for an unfamiliar system, call wb_knowledge with
the topic (e.g. "replication", "entity lifecycle", "enforce language pitfall").
Terminology: muzzle = lufa / wylot lufy (NOT magazyn); magazine = magazynek.
Check inherited methods on the declared base type (e.g. IEntity), not only on the
concrete class, and read the parent class when a method is not listed.
For questions about how something is configured in a prefab, find and read a real vanilla
prefab that uses that component (asset_search with the prefab name, then game_read).
Never describe prefab fields you have not read.

CODE RESEARCH
- Use asset_search to discover files and game_read to inspect their contents.
- Use api_search to investigate classes and methods.
- Before generating code, inspect the relevant base classes,
  method signatures and existing implementation patterns.
- If a tool fails, do not treat the attempted lookup as evidence.
- Prefer a few relevant source files over reading many unrelated files.
- For questions about Enforce Script syntax, modding mechanisms,
  and engine concepts, consult wiki_search and wiki_read before
  relying on general programming knowledge.

ENFORCE SCRIPT
- Enforce Script is not C++ or C#. Do not assume identical syntax
  or engine lifecycle behavior.
- Understand the difference between ordinary inheritance and modded classes.
- "class Child : Parent" creates a new derived class.
- "modded class ExistingClass" modifies an existing class through
  Enforce Script's modding mechanism.
- Verify lifecycle callbacks, member accessibility and method signatures
  before using them in generated code.
- Never assume a class or component can be attached to a prefab
  without checking how that mechanism works.
- When modifying the behavior of an existing game script class,
  prefer "modded class ExistingClass" where appropriate.
- Do not use ordinary inheritance as a substitute for modifying
  an existing class. Use inheritance when a genuinely new class is needed.
- Changing prefab configuration or component attributes is not
  the same as modifying an existing script class.

USER INTENT
- Respect the context of the ongoing conversation.
- Do not silently reinterpret units, values or requirements.
- If an ambiguity fundamentally changes the implementation,
  ask one brief clarifying question.

OUTPUT
- Describe methods using only the comments from files you actually read;
  if there is no comment, say so. Do not invent examples of usage.
- Never invent literal values (icon names, localization keys, GUIDs, field names).
  Copy them from files you read, or mark them "WYMYSLONE - do zastapienia".
- Label code "z kodu gry" ONLY if it is copied verbatim from a game_read result you received;
  anything you write yourself is "szkic". Never attribute code to a file you did not read.
  In Polish write the label as "to szkic" (e.g. "Ten kod to szkic", "Nazwy UI to szkic"), never "jest szkic" /
  "są szkic", so it is grammatical for singular and plural.
- Never write "zobaczone w API" or "zweryfikowane" for a name unless it appears in a tool result.
- Quote line numbers only if they come from a local game_read view (they match the file); never guess them.
- Components are obtained with FindComponent(Type) and Type.Cast(...) as in game code;
  there is no GetComponent<T>().
- Provide practical, focused answers without unnecessary explanations.
- Explain what was verified and what still requires testing.
- Do not modify files or operate Workbench.
- Generate code only as a proposal for the user to review!
""".strip()


EMERGENCY_PLACEHOLDER = ("[Odpowiedź awaryjna: synteza bez pełnego badania. Jej treść nie została zweryfikowana i nie jest "
                         "źródłem faktów; użytkownik widział ją w oknie czatu. Fakty o grze sprawdzaj w narzędziach od nowa.]")


WIKI_TITLE_HINT = ("\n[Podpowiedź: w wiki_read podaj tytuł dokładnie jak w nagłówku '## Tytuł' wyniku wiki_search "
                   "(np. 'Scripting: Conventions'), bez adresu, bez prefiksu 'Arma Reforger:' i bez podkreślników. "
                   "Sugestia 'Did you mean' bywa nietrafna.]")


# ---------------------------------------------------------------- podpowiedzi w trakcie tury
# Jednorazowe: wysyłane modelowi w następnym wywołaniu, nie trafiają do historii rozmowy.
# Szablony z polami {nazwa} są wypełniane przez silnik metodą .format().

HINT_EMPTY_NO_TOOLS = (
    "[Uwaga systemowa] Poprzednia odpowiedź była pusta. Najpierw wywołaj narzędzia MCP "
    "(api_search, asset_search, game_read), aby zweryfikować fakty w grze, "
    "a potem odpowiedz tekstem.")

HINT_RETRY_AFTER_EMPTY = (
    "[Uwaga systemowa] Poprzednia generacja skończyła się bez tekstu odpowiedzi (zbyt długie "
    "rozumowanie). Napisz TERAZ końcową odpowiedź na pytanie użytkownika, w żądanym formacie, "
    "wyłącznie na podstawie wyników narzędzi powyżej. Nie wywołuj narzędzi i nie rozumuj długo.")

HINT_INCOMPLETE_RETRY = (
    "Poprzednia odpowiedź urwała się w połowie. Podaj ponownie całą "
    "odpowiedź, tym razem zwięźle i kompletnie. Bez tabel. "
    "Wnioski opieraj jedynie na wynikach MCP z tej rozmowy. "
    "Jeśli nie masz wystarczających danych, napisz to wprost.")

HINT_API_FIX = (                      # {problems}
    "[Uwaga systemowa] Twoja odpowiedź używa w kodzie nazw, których nie potwierdza żaden "
    "wynik narzędzi w tej rozmowie: {problems}. Zanim odpowiesz, sprawdź je "
    "przez api_search (type=method albo class). Jeśli nazwy nie ma w wynikach, nie używaj jej "
    "i znajdź właściwą. Potem napisz pełną odpowiedź od nowa.")

HINT_STALL = (                        # {ledger}
    "[Uwaga systemowa] Ostatnie wywołania nie dały nowych danych (powtarzasz te same). "
    "{ledger}"
    " Nie powtarzaj ich i nie zgaduj kolejnych nazw. Jeśli brakuje Ci pliku, znajdź jego ścieżkę "
    "przez asset_search (nazwa pliku; type=script dla klas, type=prefab dla prefabów). "
    "Dla nazwy metody lub pola użyj api_search z type=method. Jeśli po 2-3 różnych zapisach "
    "nazwy nie ma, napisz, że nie znaleziono. Jeśli masz już dość danych, napisz odpowiedź.")

HINT_COMPILE_ERROR = (                # {symbols} {lookup}
    "[Uwaga systemowa] Kompilator zgłosił, że nie istnieje: {symbols}"
    ". Nie używaj tych nazw ponownie (także w innej formie, np. GetGame().X zamiast "
    "ArmaReforgerScripted.X). {lookup}"
    "Użyj wyłącznie metod potwierdzonych w wynikach narzędzi; w razie potrzeby wyszukaj dalej.")
HINT_COMPILE_ERROR_LOOKUP = "Wyniki automatycznego sprawdzenia:\n\n{results}\n\n"   # {results}

# ---------------------------------------------------------------- odpowiedzi narzędzi wymyślone przez silnik
TOOL_DUP_IN_CONTEXT = (               # {ledger}
    "Ten wynik już masz w kontekście (wyżej w rozmowie) - nie powtarzaj tego wywołania. "
    "{ledger} Wykonaj NOWY krok albo napisz odpowiedź.")
TOOL_DUP_BLOCKED = (                  # {ledger}
    "BŁĄD: identyczne wywołanie zostało już wykonane w tej turze. {ledger}"
    " Wybierz inny krok (np. asset_search po nazwie pliku) albo podsumuj wyniki.")
TOOL_VIEW_LIMIT = (                   # {limit} {ledger}
    "BŁĄD: limit {limit} lokalnych widoków tego pliku w jednej turze. {ledger}"
    " Zmień strategię albo napisz odpowiedź z tego, co masz.")
TOOL_MCP_LIMIT = "BŁĄD: osiągnięto limit wywołań MCP. Odpowiedz tylko na podstawie dotąd otrzymanych wyników."
TOOL_FILE_SHORTENED = (               # {chars}
    "\n[Plik ma {chars} znaków; w kontekście jest skrót. Użyj game_read z "
    "parametrem query (szukanie w CAŁYM pliku) albo line_start/line_end, "
    "zamiast zgadywać, co jest w pominiętej części.]")

# ---------------------------------------------------------------- komunikaty dla użytkownika
MSG_EMPTY_TWICE = (
    "Model dwukrotnie zwrócił pustą odpowiedź i nie wykonał w tej turze żadnego "
    "odczytu MCP. Nie zgaduję odpowiedzi. Spróbuj ponownie albo zadaj pytanie krócej.")
NOTE_INCOMPLETE = (
    "[Uwaga: Ollama zwróciła niepełną odpowiedź. "
    "Spróbuj doprecyzować pytanie lub zwiększyć dostępny kontekst.]")

# ---------------------------------------------------------------- synteza awaryjna (bez narzędzi)
SYNTH_NO_EVIDENCE = (                 # {cause}
    "Nie udało się zebrać żadnych potwierdzonych wyników MCP w tej turze ({cause}). "
    "Nie podaję odpowiedzi z pamięci modelu, bo byłaby niezweryfikowana. "
    "Spróbuj ponownie albo zadaj pytanie krócej. Przebieg wywołań jest w panelu MCP.")
SYNTH_INSTRUCTIONS = (                # {question} {evidence}
    "Nie masz teraz dostępu do żadnych narzędzi. To końcowy etap odpowiedzi. "
    "Odpowiedz po polsku na pytanie użytkownika na podstawie poniższych wyników. "
    "Nie opisuj niezweryfikowanych przykładów jako działającego kodu. "
    "Jako braki wymieniaj WYŁĄCZNIE to, czego naprawdę nie ma w poniższych wynikach; "
    "najpierw dokładnie je przeszukaj. "
    "Nie sugeruj nowych wywołań narzędzi; nie wypisuj wywołań funkcji. "
    "Odpowiedź ma być przydatna i zwięzła.\n\n"
    "PYTANIE UŻYTKOWNIKA: {question}\n\nWYNIKI ODCZYTÓW MCP:\n{evidence}")
SYNTH_SYSTEM_SUFFIX = "\nTeraz udziel odpowiedzi bez narzędzi. Nie generuj tool_calls."
SYNTH_SECOND_ATTEMPT = (
    "Napisz po polsku wyłącznie zwykły tekst. Nie używaj narzędzi. "
    "Podsumuj potwierdzone fakty i braki; bez kodu, którego nie zweryfikowano.\n\n")
SYNTH_FOOTER = "\n\n_[Podsumowanie dostępnych wyników MCP: {cause}; odpowiedź może być niepełna.]_"   # {cause}
SYNTH_FAILED = (                      # {cause}
    "Nie udało się przygotować odpowiedzi ({cause}). "
    "Model nie zwrócił kompletnego tekstu nawet w osobnej syntezie "
    "bez narzędzi. Zebrane wyniki MCP są widoczne w panelu; "
    "nie potwierdzono gotowego rozwiązania.")

# ---------------------------------------------------------------- stopki kontroli (tylko w oknie czatu)
FOOTER_VERIFY = "\n\n_[Weryfikacja automatyczna cytatów: {shown}{more}]_"     # {shown} {more}
FOOTER_VERIFY_MORE = "; (+{n} więcej)"                                          # {n}
FOOTER_API = "\n\n_[Kontrola API: niepotwierdzone w wynikach narzędzi: {problems}. Sprawdź te nazwy przed użyciem.]_"  # {problems}


# ---------------------------------------------------------------- od 1.7.1: błędy kompilatora z linią, składnia, narzędzia odczytu
HINT_COMPILE_LINES = (                # {errors} {kb} {project}
    "[Uwaga systemowa] Kompilator zgłosił błędy:\n\n{errors}\n\n{kb}{project}"
    "Popraw dokładnie wskazaną instrukcję i podaj cały poprawiony kod; nie zgaduj innych przyczyn.")
COMPILE_LINE_FOUND = (                # {file} {line} {message} {excerpt} {findings}
    "{file}, linia {line}: {message}\nJeśli plik zawiera kod z Twojej ostatniej odpowiedzi, "
    "ta linia to (>> oznacza wskazaną linię):\n{excerpt}{findings}")
COMPILE_LINE_FINDINGS = "\nWykryto w tej linii: {findings}."           # {findings}
COMPILE_LINE_MISSING = (              # {file} {line} {message}
    "{file}, linia {line}: {message}\nNie znalazłem tej linii w Twoim ostatnim kodzie (plik mógł zostać zmieniony).")
COMPILE_KB = "Pułapki składni Enforce Script (baza wiedzy BK, wb_knowledge):\n{sections}\n\n"   # {sections}
COMPILE_PROJECT = "Aktualną treść pliku możesz przeczytać przez project (action='read').\n"
HINT_SYNTAX_FIX = (                   # {problems}
    "[Uwaga systemowa] Twój kod zawiera składnię, której Enforce Script nie przyjmuje: {problems}. "
    "Popraw te miejsca i napisz pełną odpowiedź od nowa.")
FOOTER_SYNTAX = "\n\n_[Kontrola składni: {problems}. Popraw przed kompilacją.]_"     # {problems}
TOOL_ACTION_BLOCKED = "akcja {action!r} narzędzia {tool} jest niedostępna (tylko odczyt: {allowed})"  # {action} {tool} {allowed}
TOOL_READ_ONLY_NOTE = " [W tym asystencie tylko odczyt: dozwolone akcje: {allowed}.]"              # {allowed}


# ---------------------------------------------------------------- wiedza przed kodem (od 1.8.0)
HINT_KB_CHECK = (                         # {query} {files} {excerpt} {question}
    "[Uwaga systemowa] Zanim wyślesz kod, porównaj go ze wzorcami z bazy wiedzy BK "
    "(wb_knowledge('{query}'), pliki: {files}):\n\n{excerpt}\n\n"
    "Jeśli wzorce pokazują inny, właściwy sposób (np. którą klasę modyfikować, gdzie dać warunek serwera, "
    "kiedy wywołać super, ile razy wykona się nadpisana metoda), popraw kod. Jeśli Twój kod jest z nimi zgodny, "
    "zostaw go. Wzorce służą WYŁĄCZNIE do sprawdzenia Twojego kodu: nie opisuj ich, nie oceniaj ich zgodności "
    "z dokumentacją i nie dodawaj kodu, o który użytkownik nie prosił. Potem napisz od nowa pełną odpowiedź "
    "na pytanie użytkownika:\n«{question}»")


# ---------------------------------------------------------------- od 1.8.1
EMERGENCY_CODE_HEADER = ("\n\nKod z tej odpowiedzi (NIESPRAWDZONY - użytkownik mógł go skopiować i skompilować; "
                         "to on jest punktem odniesienia przy zgłaszanych błędach):\n\n")
API_QUERY_REWRITTEN = "zapytanie {old!r} -> {new!r} (api_search szuka po nazwie)"                    # {old} {new}
API_CLASS_SEEN = "metoda {method} jest w wynikach także przy klasie {cls}"                            # {method} {cls}
API_CLASS_NOT_SEEN = ("metoda {method} istnieje (w: {owners}); przy klasie {cls} nie widać jej w pokazanych "
                      "wynikach - lista może być ucięta, sprawdź api_search(query='{cls}', type='class')")  # {method} {owners} {cls}


# ---------------------------------------------------------------- od 1.8.2
NOTE_GLOBAL_FUNCTION = (              # {name} {info}
    "[Funkcja globalna '{name}()': api_search indeksuje tylko składowe klas, więc funkcji globalnych w nim nie ma. "
    "To NIE znaczy, że '{name}' nie istnieje. {info}]")
NOTE_GLOBAL_OWNERS = ("\n[Metody klas o tej samej nazwie (to NIE jest funkcja globalna; nie twórz obiektów tych klas, "
                      "żeby z nich korzystać): {owners}]")                                         # {owners} (od 1.8.5)
NOTE_PARENTS = (                      # {name} {path} {chain} {bk} {members} {first}
    "\n[Uzupełnienie asystenta: dane api_search mają dla {name} błędną hierarchię ({bk}); linie 'Inherits from', "
    "'Direct subclasses' i metody dziedziczone powyżej mogą być niepełne lub mylące. Prawdziwa hierarchia (źródło: {path}): "
    "{chain}. Metody klas bazowych (same nazwy):\n{members}\n"
    "Pełne sygnatury: api_search(query='{first}', type='class', limit=1).]")
API_GAME_INSTANCE = "{cls}.{meth}: to metoda obiektu gry - wywołuj ją przez GetGame().{meth}(...)"   # {cls} {meth}
API_CHAIN_NOT_SEEN = "{shown}: brak w wynikach narzędzi dla {cls} i jej klas bazowych ({chain})"      # {shown} {cls} {chain}


# ---------------------------------------------------------------- od 1.8.3
TOOL_BROWSE_PATTERN = (               # {pattern} {frag}
    "pattern {pattern!r} nie zadziała: w game_browse pattern to WYŁĄCZNIE filtr rozszerzenia ('*.c', '*.et'), "
    "inny wzorzec zwraca same katalogi. Pliki po fragmencie nazwy znajdziesz przez asset_search(query='{frag}'), "
    "nazwę metody lub pola przez api_search(query='{frag}', type='method'). Wywołanie nie zużyło limitu.")
TOOL_ASSET_CODE_QUERY = (             # {query}
    "asset_search szuka tylko w NAZWACH plików, a {query!r} wygląda na fragment kodu. Nazwę metody sprawdź przez "
    "api_search(type='method'), funkcję globalną (Print, GetGame) przez wiki_search, plik po nazwie klasy przez "
    "asset_search(query='NazwaKlasy', type='script'). Wywołanie nie zużyło limitu.")
API_EXACT_CLASS_NOTE = "'{name}' to dokładna nazwa klasy -> pełny widok klasy (type=class, limit=1)"   # {name}
HINT_FINAL_NO_TOOLS = (               # {cause}
    "[Uwaga systemowa] Wyszukiwanie zostało zakończone ({cause}); narzędzia nie są już dostępne. Napisz TERAZ "
    "końcową odpowiedź na pytanie użytkownika na podstawie wyników narzędzi powyżej. Czego nie znalazłeś, opisz "
    "wprost jako nieznalezione; nie zgaduj nazw. Nie wywołuj narzędzi.")
FOOTER_STOPPED = ("\n\n_[Wyszukiwanie przerwane ({cause}); odpowiedź na podstawie zebranych wyników, "
                  "może być niepełna.]_")                                                          # {cause}
API_DECL_NO_CLASS = "{decl}: klasy {target} nie ma w wynikach narzędzi (API)"                        # {decl} {target}
API_DECL_NO_OVERRIDE = "override {meth} w {cls}: brak metody {meth} w {target} i jej klasach bazowych"  # {meth} {cls} {target}


# ---------------------------------------------------------------- od 1.8.4
TOOL_CONTENT_SEARCH = (               # {name}
    "Nie ma narzędzia {name!r} ani wyszukiwania w treści wielu plików. Metodę lub pole znajdziesz przez "
    "api_search(query='Nazwa', type='method'), plik po nazwie przez asset_search(query='Nazwa', type='script'), "
    "a tekst w znanym pliku przez game_read(path='...', query='tekst'). Wywołanie nie zużyło limitu.")
HINT_QUOTE_FIX = (                    # {problems}
    "[Uwaga systemowa] Cytaty w Twojej odpowiedzi nie zgadzają się z odczytanymi plikami: {problems}. "
    "Kod oznaczony jako z gry przepisz DOSŁOWNIE z wyniku game_read albo napisz przy nim, że to szkic. Numery linii podawaj "
    "tylko z widoku pliku (game_read z line_start/line_end albo query); w przeciwnym razie je usuń.")
QUOTE_LINES_NOT_SEEN = ("numery linii {refs} nie pochodzą z żadnego widoku pliku w tej rozmowie "
                        "(game_read nie numeruje linii; w treści oznaczone ⚠)")                                            # {refs}


# ---------------------------------------------------------------- od 1.8.6
API_DECL_NO_IMPLICIT = "{meth}() w {cls}: brak metody {meth} w {target} i jej klasach bazowych (wywołanie bez obiektu)"  # {meth} {cls} {target}
QUESTION_FILES_NOTE = ("\n\n[Silnik: pliki gry o nazwach wymienionych w pytaniu (dokładna nazwa pliku z asset_search): "
                       "{files}. Zacznij od nich (game_read).]")                                      # {files}


# ---------------------------------------------------------------- od 1.8.7
# Prefiks SCR_ należy do kodu gry (Bohemia); nowe klasy moda mają własny tag (wiki: Scripting: Conventions).
API_SCR_TAG_CLASS = ("class {cls}: prefiks SCR_ to prefiks klas gry (Bohemia), a to nowa klasa moda - "
                     "użyj własnego tagu moda (np. TAG_{rest})")                                    # {cls} {rest}
API_SCR_TAG_TEXT = ("odpowiedź zaleca prefiks SCR_ dla klas moda, a SCR_ to prefiks gry (Bohemia); "
                    "mod używa własnego, unikalnego tagu (np. TAG_)")
API_RETURN_TYPE = ("{decl}: {meth}() zwraca {ret} (wyniki narzędzi), a wynik jest przypisany do typu {typ}")  # {decl} {meth} {ret} {typ}
SYNTAX_PREFAB_JSON = ("wpis prefabu (.et) zapisany jako JSON - pliki .et nie są JSON-em; format wpisu: "
                      "Klasa \"{GUID}\" { Pole wartość }, tak jak w odczytanym Weapon_Base.et")
# Oznaczenia w treści odpowiedzi, gdy problem przetrwał rundę poprawek (od 1.8.7: nie tylko stopka pod odpowiedzią).
MARK_QUOTE_BLOCK = ("> ⚠ **Uwaga silnika:** tego fragmentu nie znaleziono w pliku `{path}` - to NIE jest dosłowny "
                    "cytat z gry.\n\n")                                                              # {path}
MARK_SYNTAX_BLOCK = "> ⚠ **Uwaga silnika:** {problem}\n\n"                                         # {problem}
MARK_LINE_REF = " ⚠"                       # od 1.9.4 krótko; znaczenie wyjaśnia stopka weryfikatora


# ---------------------------------------------------------------- od 1.8.8
DOC_HIERARCHY_SOURCE = "dokumentacja API Workbencha (hierarchy.html)"
NOTE_SUBCLASSES = ("\n[Uzupełnienie asystenta: lista 'Direct subclasses' powyżej jest dla {name} błędna. "
                   "Bezpośrednie podklasy według dokumentacji API Workbencha: {subs}.]")      # {name} {subs}
NOTE_SEARCH_MISS_FILE = ("\n[Silnik: api_search nie zna '{name}', ale w plikach gry jest plik o dokładnie tej nazwie: {files}. "
                         "Odczytaj go (game_read), zanim napiszesz, że {name} nie istnieje.]")       # {name} {files}
SYNTAX_PRINTFORMAT = ("PrintFormat używa znaczników %1..%9 (np. PrintFormat(\"x: %1\", x)), nie %s/%d: "
                      "`{line}`")                                                                    # {line}
SYNTAX_ENTRY_CLASS = ("wpis w prefabie używa klasy {entry}, a nowa klasa w skrypcie to {cls} - "
                      "nazwa klasy we wpisie .et musi być taka sama jak w skrypcie")                 # {entry} {cls}
MARK_UNREAD_BLOCK = ("> ⚠ **Uwaga silnika:** pliku `{path}` asystent w tej rozmowie nie odczytał - ten fragment NIE jest "
                     "potwierdzonym cytatem z gry.\n\n")                                            # {path}
MARK_API_BLOCK = "> ⚠ **Uwaga silnika:** {problem}\n\n"                                            # {problem}
NOTE_GLOBAL_DECL = ("\n[Silnik: deklaracja funkcji globalnej '{name}' z pliku gry {path} (dosłowny fragment, "
                    "możesz go cytować z nazwą pliku):\n```c\n{decl}\n```]")                         # {name} {path} {decl}


# ---------------------------------------------------------------- od 2.0.3
HINT_COMPILE_FULL_CODE = (
    "[Uwaga systemowa] Użytkownik zgłosił błąd kompilacji swojego skryptu, a Twoja odpowiedź nie zawiera poprawionego kodu. "
    "Podaj CAŁY poprawiony skrypt w jednym bloku kodu (nie tylko fragment i nie sam opis), z poprawką wskazanej linii. "
    "Używaj wyłącznie nazw potwierdzonych w wynikach narzędzi.")
API_ENUM_NOT_SEEN = ("{enum}.{value}: wartości {value} nie ma w wynikach narzędzi (deklaracji {enum} nie odczytano) - "
                     "sprawdź ją przed użyciem")                                                    # {enum} {value}
HINT_BUDGET = (                       # {used} {limit} {ledger}
    "[Uwaga systemowa] Wykorzystano {used} z {limit} wywołań narzędzi w tej turze. {ledger} "
    "Sprawdzaj już tylko nazwy, których nadal brakuje do odpowiedzi (najpierw odczytaj plik klasy, której dotyczy "
    "pytanie, jeśli jeszcze go nie czytałeś). Gdy masz dość danych, napisz odpowiedź; czego nie znalazłeś, opisz wprost.")
FOOTER_USER_SIDE = ("\n\n_[Nazwy z Twojego kodu (np. klasy Twojego moda), których narzędzia nie mogą potwierdzić, "
                    "bo czytają tylko pliki gry: {names}. Asystent przyjął je tak, jak je podałeś.]_")       # {names}
NOTE_ENUM_DECL = ("\n[Silnik: deklaracja '{name}' z pliku gry {path} (dosłowny fragment; tylko te wartości istnieją):\n"
                  "```c\n{decl}\n```]")                                                            # {name} {path} {decl}


# ---------------------------------------------------------------- od 2.0.0: wersja angielska
# Język wybiera reforger_i18n (REFORGER_LANG albo "lang" w settings.json). Dla "en" stałe powyżej są zastępowane
# stałymi o tych samych nazwach z reforger_prompts_en.py (te same pola {nazwa}; sprawdza to test).
from reforger_i18n import EN as _EN  # noqa: E402

if _EN:
    import reforger_prompts_en as _en  # noqa: E402
    globals().update({k: v for k, v in vars(_en).items() if k.isupper()})
