class Cuenta:

    def __init__(
        self,
        id_cuenta,
        id_usuario,
        saldo_actual
    ):

        self.id_cuenta = id_cuenta
        self.id_usuario = id_usuario
        self.saldo_actual = saldo_actual


    def depositar(self, monto):

        self.saldo_actual += monto

        return self.saldo_actual


    def retirar(self, monto):

        if monto > self.saldo_actual:

            return "Fondos insuficientes"

        self.saldo_actual -= monto

        return self.saldo_actual