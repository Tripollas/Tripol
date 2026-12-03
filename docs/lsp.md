# Servidor de lenguaje nativo / Native language server

La CLI de desarrollo v0.31 incluye `tripc lsp`. Inícialo mediante un cliente LSP que use JSON-RPC por entrada y salida estándar. El servidor busca las bibliotecas al lado de `tripc`, en `stdlib` del directorio de trabajo o en `TRIPOL_STDLIB`. Los diagnósticos se producen con el lexer, el parser y el análisis semántico del compilador nativo. Una importación local abierta en el editor usa el contenido sin guardar. El servidor recibe posiciones UTF-16 y publica diagnósticos sobre la versión del documento que analizó.

The v0.31 development CLI includes `tripc lsp`. Start it from a client that uses JSON-RPC over stdin and stdout. The server finds the standard library beside `tripc`, in the working directory's `stdlib`, or through `TRIPOL_STDLIB`. Diagnostics use the native compiler's lexer, parser and semantic analysis. An open local import uses the unsaved editor buffer. The server uses UTF-16 positions and returns diagnostics for the document version it analyzed.

En VS Code, instala el VSIX de prueba, activa `tripol.nativeLanguageServer` en un espacio de trabajo de confianza y apunta `tripol.nativeCompilerPath` a la CLI nativa. El servidor admite autocompletado de módulos y declaraciones, información de firmas mediante hover, definiciones, símbolos y formateo. La extensión conserva su catálogo para métodos y completado de configuración especializado. [Pruebas](../compiler/test_lsp.py)

In VS Code, install the development VSIX, enable `tripol.nativeLanguageServer` in a trusted workspace and point `tripol.nativeCompilerPath` at the native CLI. The server supports module and declaration completion, signature information through hover, definitions, document symbols and formatting. The extension keeps its catalog for methods and specialized configuration completion. [Tests](../compiler/test_lsp.py)

El servidor procesa actualizaciones de documento completo en serie. Se admiten 32 documentos abiertos de hasta 256 KiB y tramas de entrada de hasta 1 MiB. El cliente puede descartar solicitudes canceladas. Quedan pendientes la interrupción del análisis en curso, las referencias, el renombrado seguro, las ayudas de parámetros y la inferencia contextual en hover para variables locales.

The server processes full-document updates serially. It accepts 32 open documents up to 256 KiB each and input frames up to 1 MiB. The client can discard cancelled requests. Interrupting in-flight analysis, references, safe rename, signature help and contextual hover for inferred locals remain pending.
