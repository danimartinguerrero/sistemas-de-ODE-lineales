# Ajusta en la versión clara los pies de figura que nombran colores del original oscuro
# («líneas blancas» -> «líneas oscuras»). Sustituye la palabra en los operadores TJ y compensa
# la diferencia de anchura (Latin Modern Roman 10) con el ajuste que sigue a la palabra.
#   python3 pies.py entrada.pdf salida.pdf
import sys, pikepdf
CAMBIOS = [(b'blancas', b'oscuras', 3228 - 3180)]   # anchuras en milésimas de em

def main(entrada, salida):
    pdf = pikepdf.open(entrada); n = 0
    for pg in pdf.pages:
        instrs = pikepdf.parse_content_stream(pg); cambiado = False
        for i, (ops, op) in enumerate(instrs):
            if str(op) != 'TJ': continue
            arr = list(ops[0]); toc = False
            for j, x in enumerate(arr):
                if not isinstance(x, pikepdf.String): continue
                b = bytes(x)
                for viejo, nuevo, dw in CAMBIOS:
                    if viejo in b:
                        arr[j] = pikepdf.String(b.replace(viejo, nuevo))
                        if j + 1 < len(arr) and not isinstance(arr[j+1], pikepdf.String):
                            arr[j+1] = float(arr[j+1]) - dw
                        else:
                            arr.insert(j+1, -dw)
                        toc = True; n += 1
            if toc:
                instrs[i] = pikepdf.ContentStreamInstruction([pikepdf.Array(arr)], op); cambiado = True
        if cambiado:
            pg.Contents = pdf.make_stream(pikepdf.unparse_content_stream(instrs))
    pdf.save(salida); print('pies corregidos:', n)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
