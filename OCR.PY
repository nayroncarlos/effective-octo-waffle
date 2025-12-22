def executar_extracao():
    lbl_status.config(text="Analisando...", fg="blue")
    janela.update()

    img_clipboard = ImageGrab.grabclipboard()

    if not isinstance(img_clipboard, Image.Image):
        lbl_status.config(text="Sem imagem!", fg="red")
        messagebox.showwarning("Atenção", "Copie a imagem da tabela.")
        return

    try:
        img = tratar_imagem_hibrida(img_clipboard)

        config = (
            "--psm 6 "
            "-c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,"
        )

        texto = pytesseract.image_to_string(img, lang="eng", config=config)
        linhas = texto.split("\n")

        texto_para_copiar = ""
        contador = 0

        print("\n" + "=" * 60)
        print(" EXTRAÇÃO BASEADA NO ÚLTIMO NÚMERO DA LINHA ")
        print("=" * 60)

        for linha in linhas:
            linha = linha.strip()
            if len(linha) < 10:
                continue

            # Normalização
            linha = linha.replace("O", "0").replace(",", "").replace(".", "")
            linha = re.sub(r'\s{2,}', ' ', linha)

            # Extrai todos os números da linha
            numeros = re.findall(r'\d+', linha)

            if len(numeros) < 3:
                continue

            numero_pedido = numeros[-1]  # 🎯 SEMPRE O ÚLTIMO

            if numero_pedido != "0":
                continue

            print(f"✔ LINHA VÁLIDA: {linha}")

            # Produto = segundo número (regra do layout)
            codigo_produto = numeros[1]

            # Embalagem
            emb_match = re.search(r'(CX|KG|UN)\s?\d+', linha)
            embalagem = emb_match.group() if emb_match else ""

            # Quantidade (penúltimo número)
            quantidade = numeros[-2]

            texto_para_copiar += f"{codigo_produto}\t{embalagem}\t{quantidade}\n"
            contador += 1

        print("=" * 60)

        if contador:
            pyperclip.copy(texto_para_copiar)
            lbl_status.config(
                text=f"Sucesso! {contador} item(ns) copiado(s).",
                fg="green"
            )
        else:
            lbl_status.config(
                text="Nenhum pedido com número ZERO encontrado.",
                fg="orange"
            )

    except Exception as e:
        lbl_status.config(text="Erro!", fg="red")
        messagebox.showerror("Erro", str(e))
