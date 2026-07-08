---
name: og-generator
alias: gerador_og_share
description: Cria e gera a imagem de compartilhamento do site (og-share.png) no formato recomendado de 1200x630 pixels com alta fidelidade visual, preservando gradientes de texto, canal alfa e mockups 3D via HTML/CSS e html-to-image.
tags: [og-share, design, marketing, banner, exportação, html-to-image, screenshot]
triggers: ["gerar og-share", "criar banner de compartilhamento", "gerador og-share", "exportar og-share", "gerar imagem de compartilhamento", "gerar og-share.png"]
---

# Propósito

Use esta skill quando o usuário solicitar a criação ou atualização da imagem de compartilhamento social (Open Graph) do site (`images/og-share.png`) ou quando houver mudanças no posicionamento visual da marca, slogan, mockups e paleta de cores que exijam a re-geração do banner de forma nítida e profissional.

# Pré-requisitos

- Logotipo do projeto em formato de imagem na pasta `images/` (preferencialmente `.webp`).
- Mockups ou capturas de tela do painel/aplicativo móvel para compor o lado visual do banner.
- Acesso à porta do Live Server local ou abertura do arquivo via protocolo `file://` com permissões adequadas.

# Instruções de Execução

## 1. Localizar ou Instanciar o Template de Geração
- O template base para o gerador interativo está localizado em `.agents/skills/og-generator/resources/og-template.html`.
- Copie o arquivo para a raiz do workspace como `og-template.html` para torná-lo acessível ao Live Server.

## 2. Ajustar Textos e Identidade Visual (HTML/CSS)
- **Marca e Slogan:** Ajuste a área `.logo-area` no HTML e configure o tamanho do logo em `.logo-img` e do nome em `.brand-name` no CSS.
- **Destaques em Gradiente:** Para textos com gradiente (ex: marcas ou mensageiros como WhatsApp/Telegram), utilize o padrão CSS de gradiente de texto. Certifique-se de incluir a propriedade de compatibilidade:
  ```css
  background: linear-gradient(...);
  -webkit-background-clip: text;
  background-clip: text; /* Obrigatório para lints e compatibilidade */
  -webkit-text-fill-color: transparent;
  ```
- **Disposição 3D dos Mockups:** Ajuste as posições (`bottom`, `left`, `right`) e as transformações de rotação (`transform: perspective(...) rotateY(...) rotateX(...)`) das imagens dos telefones para evitar sobreposição excessiva de conteúdo importante.

## 3. Exportação via html-to-image no Browser (Recomendado)
Para gerar e baixar a imagem de forma interativa com 100% de suporte a recursos de CSS modernos (incluindo gradientes de texto e rotações 3D):
1. Inicie o Live Server e abra o arquivo `og-template.html` no navegador (URL típica: `http://localhost:5500/og-template.html`).
2. Clique no botão **Exportar Imagem (1200x630)**.
3. O download do arquivo `og-share.png` será iniciado automaticamente em resolução 2x (nitidez perfeita de 2400x1260).
4. Substitua o arquivo da pasta `images/og-share.png` pelo arquivo baixado.

## 4. Captura Automatizada via Subagente de Navegador
Se a geração precisar ser executada de forma autônoma pelo agente, dispare a ferramenta `browser_subagent` com a seguinte instrução:
- **Tarefa do Subagente:**
  1. Abrir a página do Live Server `http://localhost:5500/og-template.html` (não utilizar a URL local `file://` para evitar bloqueios do navegador).
  2. Ajustar a viewport do browser para exatamente `1200` de largura e `630` de altura.
  3. Aguardar 3 segundos para garantir a renderização de todas as imagens e carregamento completo das fontes remotas do Google Fonts.
  4. Capturar um screenshot focado exclusivamente na viewport (ou no elemento `#banner`) e salvá-lo como um artefato.
  5. Copiar o screenshot final gerado para a pasta `images/og-share.png` do repositório.

# Regras e Restrições

- **Dimensão Padrão:** O banner final deve possuir a proporção exata de `1.91:1` (idealmente 1200 x 630 pixels) para correta indexação no Facebook, LinkedIn, WhatsApp e Telegram.
- **Biblioteca de Captura:** **NUNCA use a biblioteca `html2canvas`** para elementos contendo gradientes de texto ou transformações 3D complexas. O `html2canvas` desenhará caixas sólidas pretas/azuis/verdes opacas em volta das fontes devido à falta de suporte para `background-clip: text`. Sempre utilize a biblioteca **`html-to-image`** via CDN.
- **Object URLs e Blobs:** Para exportação no frontend, use o método `htmlToImage.toBlob()` e gere uma Object URL temporária via `URL.createObjectURL(blob)` para download. **NUNCA use `canvas.toDataURL()`** para imagens grandes, pois o Google Chrome bloqueia ou corrompe strings base64 gigantes (baixando arquivos vazios/corrompidos de 1.7KB com nomes UUID).
- **CORS de Fontes:** Certifique-se de adicionar `crossorigin="anonymous"` e tags de preconnect para fontes remotas (Google Fonts) no cabeçalho do HTML, permitindo que a biblioteca leia os dados do stylesheet (`cssRules`) sem disparar exceções de segurança.
