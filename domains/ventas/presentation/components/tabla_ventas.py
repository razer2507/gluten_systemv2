import flet as ft
from flet_datatable2 import DataColumn2, DataColumnSize, DataTable2

from domains.ventas.app_services.dtos import VentasBusquedaFilter
from shared.ui.components import GlutenButton, GlutenNormalText, VentasFilterDialog


class TablaVisualizacionVentas(ft.Container):
    def __init__(self, obtener_ventas_callback: callable(), **kwargs):
        super().__init__(**kwargs)
        self.expand = True
        self.padding = 24
        self.bgcolor = ft.Colors.GREY_900
        self.border = ft.Border.all(1, ft.Colors.GREY_800)
        self.border_radius = 16
        self.obtener_ventas_callback = obtener_ventas_callback
        self.filtro = VentasBusquedaFilter()
        self.filtro_dialog = VentasFilterDialog(on_actualizar=self._actualizar_tabla)
        self.content = self._construir_tabla()

    def _obtener_filas(self) -> list[ft.DataRow]:
        ventas = self.obtener_ventas_callback(self.filtro) or []
        filas = []
        for venta in ventas:
            total = f"${float(venta.total):,.2f}" if venta.total is not None else "-"
            filas.append(
                ft.DataRow(
                    color={
                        ft.ControlState.HOVERED: ft.Colors.with_opacity(
                            0.05, ft.Colors.WHITE
                        )
                    },
                    cells=[
                        ft.DataCell(
                            ft.Text(f"#{venta.id}", size=12, color=ft.Colors.GREY_500)
                        ),
                        ft.DataCell(
                            ft.Text(str(venta.fecha), size=13, color=ft.Colors.WHITE)
                        ),
                        ft.DataCell(
                            ft.Text(
                                str(venta.cliente_id), size=13, color=ft.Colors.WHITE
                            )
                        ),
                        ft.DataCell(
                            ft.Text(
                                total,
                                size=13,
                                color=ft.Colors.ORANGE_300,
                                weight=ft.FontWeight.BOLD,
                            )
                        ),
                        ft.DataCell(self._celda_estado(venta.estado)),
                    ],
                )
            )
        return filas

    @staticmethod
    def _celda_estado(estado) -> ft.Container:
        pagado = str(estado).lower() == "pagado"
        color = ft.Colors.GREEN_400 if pagado else ft.Colors.ORANGE_300
        return ft.Container(
            padding=ft.Padding.symmetric(horizontal=10, vertical=4),
            border_radius=20,
            bgcolor=ft.Colors.with_opacity(0.12, color),
            content=ft.Text(
                str(estado).capitalize() if estado is not None else "-",
                size=12,
                color=color,
            ),
        )

    def _actualizar_tabla(self, params: dict):
        valores = {k: v for k, v in params.items() if v not in (None, "")}
        self.filtro = VentasBusquedaFilter(**valores)
        self.content = self._construir_tabla()
        self.page.pop_dialog()
        self.update()

    def _construir_datatable(self, filas: list[ft.DataRow]) -> DataTable2:
        return DataTable2(
            expand=True,
            min_width=700,
            columns=[
                DataColumn2(
                    label=GlutenNormalText(
                        value="ID", size=13, color=ft.Colors.ORANGE_400
                    ),
                    numeric=True,
                    size=DataColumnSize.S,
                ),
                DataColumn2(
                    label=GlutenNormalText(
                        value="FECHA", size=13, color=ft.Colors.ORANGE_400
                    ),
                    size=DataColumnSize.M,
                ),
                DataColumn2(
                    label=GlutenNormalText(
                        value="CLIENTE", size=13, color=ft.Colors.ORANGE_400
                    ),
                    size=DataColumnSize.S,
                ),
                DataColumn2(
                    label=GlutenNormalText(
                        value="TOTAL", size=13, color=ft.Colors.ORANGE_400
                    ),
                    numeric=True,
                    size=DataColumnSize.M,
                ),
                DataColumn2(
                    label=GlutenNormalText(
                        value="ESTADO", size=13, color=ft.Colors.ORANGE_400
                    ),
                    size=DataColumnSize.M,
                ),
            ],
            rows=filas,
            empty=self._estado_vacio(),
            column_spacing=24,
            heading_row_color=ft.Colors.BLACK,
            heading_row_height=50,
            data_row_height=52,
            divider_thickness=0.5,
            horizontal_lines=ft.BorderSide(1, ft.Colors.GREY_800),
            border_radius=12,
        )

    def _estado_vacio(self) -> ft.Container:
        return ft.Container(
            padding=40,
            alignment=ft.Alignment.CENTER,
            content=ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=8,
                controls=[
                    ft.Icon(
                        ft.Icons.RECEIPT_LONG, size=44, color=ft.Colors.GREY_600
                    ),
                    GlutenNormalText(
                        value="No hay ventas registradas",
                        size=16,
                        color=ft.Colors.GREY_400,
                    ),
                    GlutenNormalText(
                        value="Registra tu primera venta desde el formulario",
                        size=12,
                        color=ft.Colors.GREY_600,
                    ),
                ],
            ),
        )

    def _construir_tabla(self):
        filas = self._obtener_filas()

        return ft.Column(
            expand=True,
            spacing=16,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Column(
                            spacing=2,
                            controls=[
                                GlutenNormalText(
                                    value="Ventas registradas", size=22
                                ),
                                GlutenNormalText(
                                    value=f"{len(filas)} registro(s)",
                                    size=12,
                                    color=ft.Colors.GREY_400,
                                ),
                            ],
                        ),
                        GlutenButton(
                            text="Filtros",
                            icon=ft.Icons.FILTER_ALT,
                            on_click=lambda _: self.page.show_dialog(
                                self.filtro_dialog
                            ),
                        ),
                    ],
                ),
                ft.Divider(height=1, color=ft.Colors.GREY_800),
                self._construir_datatable(filas),
            ],
        )
