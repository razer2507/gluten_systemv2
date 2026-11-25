import asyncio

import flet as ft

from domains.ventas.domain_services.strategies import CanalFactory
from shared.ui.components import (
    GlutenButton,
    GlutenDatePickerInput,
    GlutenDropdownInput,
    GlutenNormalText,
    GlutenProductsPickerInput,
)


class FormularioVentasComponent(ft.Container):
    def __init__(
        self,
        pagina_principal: ft.Page,
        clientes,
        productos,
        estados,
        on_guardar_venta_click: callable(),
    ):
        super().__init__()
        self.pagina_principal = pagina_principal
        self.clientes = clientes
        self.productos = productos
        self.estados = estados
        self.canales = CanalFactory()
        self.on_guardar_venta_click = on_guardar_venta_click
        self.content = self._construir_elementos_formulario()
        self.expand = True
        self.alignment = ft.Alignment.CENTER
        self.padding = 16

    def _construir_elementos_formulario(self):
        self.fecha_input = GlutenDatePickerInput(
            pagina_principal=self.pagina_principal,
            pista_texto="MM/DD/YY",
            etiqueta="Fecha",
        )
        self.estado_input = GlutenDropdownInput(
            pista_texto="en deuda", etiqueta="Estado", items=[ft.DropdownOption(text=estado,content=ft.Text(estado,color=ft.Colors.WHITE)) for estado in self.estados]
        )
        self.cliente_dropdown = GlutenDropdownInput(
            pista_texto="cliente",
            etiqueta="Cliente",
            items=[
                ft.DropdownOption(
                    key=str(cliente["id"]),
                    content=ft.Text(str(cliente["nombre"]),color=ft.Colors.WHITE),
                    text=cliente['nombre']
                )
                for cliente in self.clientes
            ],
        )
        self.productos_selector = GlutenProductsPickerInput(
            pagina_principal=self.pagina_principal,
            productos=self.productos,
            etiqueta="Productos",
            pista_texto="Mini Lunchhh",
        )
        self.canal_dropdown = GlutenDropdownInput(
            items=[
                ft.DropdownOption(content=ft.Text(str(canal),color=ft.Colors.WHITE),text=str(canal))
                for canal in self.canales.obtener_canales()
            ],
            etiqueta="Canal de Venta",
            pista_texto="Canal",
        )
        self.boton = GlutenButton(text="Registar Venta", on_click=self._procesar_venta)

        columna_principal = ft.Column(
            spacing=24,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Column(
                    spacing=4,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        GlutenNormalText(value="Nueva venta", size=26),
                        GlutenNormalText(
                            value="Cliente, canal y productos",
                            size=13,
                            color=ft.Colors.GREY_400,
                        ),
                    ],
                ),
                ft.Row(
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=20,
                    controls=[
                        self.cliente_dropdown,
                        self.canal_dropdown,
                        self.productos_selector,
                    ],
                ),
                ft.Row(
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=20,
                    controls=[self.estado_input, self.fecha_input],
                ),
                self.boton,
            ],
        )

        return ft.Container(
            width=900,
            padding=ft.Padding.symmetric(horizontal=32, vertical=28),
            border=ft.Border.all(1, ft.Colors.GREY_700),
            border_radius=16,
            bgcolor=ft.Colors.with_opacity(0.06, ft.Colors.WHITE),
            content=columna_principal,
        )

    async def _procesar_venta(self):
        success = True
        msg = "Venta Registrada con exito"
        try:
            res_id = self.on_guardar_venta_click(
                {
                    "fecha": self.fecha_input.valor,
                    "estado": self.estado_input.valor,
                    "cliente_id": self.cliente_dropdown.valor,
                    "canal": self.canal_dropdown.valor,
                    "productos": self.productos_selector.productos,
                }
            )
            msg += f" ID -> {res_id}"
        except Exception as e:  # noqa: BLE001
            msg = f"Error al registrar la venta -> {e}"
            success = False
        finally:
            if success:
                self.fecha_input.limpiar_entrada()
                self.fecha_input.update()
                self.estado_input.limpiar_entrada()
                self.estado_input.update()
                self.cliente_dropdown.limpiar_entrada()
                self.cliente_dropdown.update()
                self.canal_dropdown.limpiar_entrada()
                self.canal_dropdown.update()
                self.productos_selector.limpiar_entrada()
            color = ft.Colors.GREEN_700 if success else ft.Colors.RED_700
            icon = ft.Icons.CHECK if success else ft.Icons.DANGEROUS
            mensaje = ft.Banner(
                leading=ft.Icon(icon, color=color),
                content=ft.Text(msg, color=color),
                actions=[
                    ft.TextButton(
                        "Aceptar", on_click=lambda _: self.pagina_principal.pop_dialog()
                    )
                ],
                bgcolor=ft.Colors.BLACK,
                open=True,
            )
            self.pagina_principal.show_dialog(mensaje)
            await asyncio.sleep(3)
            self.pagina_principal.pop_dialog()
