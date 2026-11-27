import flet as ft
import obd
import random

def main(page: ft.Page):
    page.title = "Scanner Pro OBD2"
    page.theme_mode = ft.ThemeMode.DARK
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.padding = 20

    connection = None
    modo_demo = False

    txt_status = ft.Text("Status: Desconectado", color="red", size=16, weight="bold")
    txt_rpm = ft.Text("RPM: --", size=24, color="green")
    txt_vel = ft.Text("Velocidade: --", size=24, color="green")
    txt_temp = ft.Text("Temp. Motor: --", size=24, color="green")
    txt_erros = ft.Text("", color="yellow", size=14)

    def conectar_carro(e):
        nonlocal connection, modo_demo
        modo_demo = False
        txt_status.value = "Conectando ao ELM327..."
        txt_status.color = "orange"
        page.update()

        try:
            connection = obd.OBD("socket://192.168.0.10:35000")
            if connection.is_connected():
                txt_status.value = "Conectado ao Veículo!"
                txt_status.color = "green"
            else:
                txt_status.value = "Falha: Verifique Wi-Fi e Chave"
                txt_status.color = "red"
        except Exception:
            txt_status.value = "Erro de conexão com adaptador"
            txt_status.color = "red"
        page.update()

    def ativar_demo(e):
        nonlocal modo_demo
        modo_demo = True
        txt_status.value = "MODO DEMONSTRAÇÃO ATIVO"
        txt_status.color = "cyan"
        atualizar_dados(None)

    def atualizar_dados(e):
        if modo_demo:
            txt_rpm.value = f"RPM: {random.randint(800, 3500)}"
            txt_vel.value = f"Velocidade: {random.randint(0, 110)} km/h"
            txt_temp.value = f"Temp. Motor: {random.randint(85, 98)} °C"
        elif connection and connection.is_connected():
            rpm = connection.query(obd.commands.RPM)
            vel = connection.query(obd.commands.SPEED)
            temp = connection.query(obd.commands.COOLANT_TEMP)
            txt_rpm.value = f"RPM: {rpm.value.magnitude:.0f}" if not rpm.is_null() else "RPM: N/A"
            txt_vel.value = f"Velocidade: {vel.value.magnitude:.0f} km/h" if not vel.is_null() else "Velocidade: N/A"
            txt_temp.value = f"Temp. Motor: {temp.value.magnitude:.0f} °C" if not temp.is_null() else "Temp. Motor: N/A"
        page.update()

    def ler_erros(e):
        if modo_demo:
            txt_erros.value = "Falha Simulada:\n• P0300: Falha de ignição aleatória\n• P0171: Mistura pobre (Banco 1)"
        elif connection and connection.is_connected():
            erros = connection.query(obd.commands.GET_DTC)
            if erros.value:
                txt_erros.value = "\n".join([f"• {c}: {d}" for c, d in erros.value])
            else:
                txt_erros.value = "Nenhum erro na injeção!"
        page.update()

    def apagar_erros(e):
        if modo_demo:
            txt_erros.value = "Luz da injeção apagada (Simulação)!"
        elif connection and connection.is_connected():
            connection.query(obd.commands.CLEAR_DTC)
            txt_erros.value = "Comando enviado! Erros apagados."
        page.update()

    page.add(
        ft.Text("SCANNER AUTOMOTIVO PRO", size=24, weight="bold"),
        txt_status,
        ft.Row([
            ft.ElevatedButton("Conectar Carro", on_click=conectar_carro, bgcolor="blue", color="white"),
            ft.ElevatedButton("Modo Demo", on_click=ativar_demo, bgcolor="teal", color="white"),
        ], alignment=ft.MainAxisAlignment.CENTER),
        ft.Divider(),
        txt_rpm,
        txt_vel,
        txt_temp,
        ft.Divider(),
        ft.ElevatedButton("Atualizar Sensores", on_click=atualizar_dados, width=250),
        ft.ElevatedButton("Ler Códigos de Erro", on_click=ler_erros, width=250),
        ft.ElevatedButton("Apagar Luz da Injeção", on_click=apagar_erros, bgcolor="red", color="white", width=250),
        txt_erros
    )

ft.app(target=main)
  
