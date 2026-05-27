from cuentas import Cuenta


def transferir(
    cuenta_origen,
    cuenta_destino,
    monto
):

    if cuenta_origen.saldo_actual < monto:

        return "Saldo insuficiente"

    cuenta_origen.saldo_actual -= monto

    cuenta_destino.saldo_actual += monto

    return "Transferencia realizada"