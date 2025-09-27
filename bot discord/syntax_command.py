import discord
from discord.ext import commands, tasks
from discord import app_commands
import json
from datetime import datetime
import pytz

FILE = "tugas.json"

def load_tugas():
    try:
        with open(FILE, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {
            "TI-A": {"matkul": [], "tugas": []},
            "TI-B": {"matkul": [], "tugas": []},
            "TI-C": {"matkul": [], "tugas": []},
            "TI-D": {"matkul": [], "tugas": []}
        }

def save_tugas(data):
    with open(FILE, "w") as f:
        json.dump(data, f, indent=4)


kelas_choices = ["TI-A", "TI-B", "TI-C", "TI-D"]


ALLOWED_ROLES = [
    1409123116977885288,
    1409125237810794647,
    1409126363771830414,
    1409125925320396820
]  


class SyntaxCommand(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.reminder.start()

   
    @app_commands.command(name="add_matkul", description="Tambahkan mata kuliah baru ke kelas (Admin Only)")
    @app_commands.describe(kelas="Pilih kelas", matkul="Nama mata kuliah baru")
    async def add_matkul(self, interaction: discord.Interaction, kelas: str, matkul: str):
        if not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message("❌ Kamu tidak punya izin menambahkan matkul!", ephemeral=True)
            return

        data = load_tugas()
        if matkul not in data[kelas]["matkul"]:
            data[kelas]["matkul"].append(matkul)
            save_tugas(data)
            await interaction.response.send_message(f"✅ Matkul **{matkul}** berhasil ditambahkan ke {kelas}")
        else:
            await interaction.response.send_message(f"⚠️ Matkul **{matkul}** sudah ada di {kelas}")

    @app_commands.command(name="tugas", description="Tambahkan tugas baru")
    @app_commands.describe(
        kelas="Pilih kelas",
        matkul="Nama mata kuliah",
        nama="Nama tugas",
        deadline="Deadline format YYYY-MM-DD",
        channel="Channel reminder"
    )
    async def tugas(
        self,
        interaction: discord.Interaction,
        kelas: str,
        matkul: str,
        nama: str,
        deadline: str,
        channel: discord.TextChannel
    ):
        await interaction.response.defer(ephemeral=True)  # ⏳ kasih tahu Discord "lagi diproses"

        # cek role
        if not any(role.id in ALLOWED_ROLES for role in interaction.user.roles):
            await interaction.followup.send("❌ Kamu tidak punya izin untuk menambahkan tugas.", ephemeral=True)
            return

        # simpan data
        data = load_tugas()
        tugas_baru = {
            "matkul": matkul,
            "nama": nama,
            "deadline": deadline,
            "channel_id": channel.id
        }
        data[kelas]["tugas"].append(tugas_baru)
        save_tugas(data)

        await interaction.followup.send(
            f"✅ Tugas **{nama}** ({matkul}) ditambahkan untuk {kelas}, deadline {deadline}"
        )

    # ====== LIST TUGAS ======
    @app_commands.command(name="list_tugas", description="Lihat daftar tugas")
    @app_commands.describe(kelas="Pilih kelas", matkul="Filter berdasarkan matkul (opsional)")
    async def list_tugas(self, interaction: discord.Interaction, kelas: str, matkul: str = None):
        data = load_tugas()

        if kelas not in data:
            await interaction.response.send_message("⚠️ Kelas tidak ditemukan.")
            return

        tugas_list = data[kelas]["tugas"]
        if matkul:
            tugas_list = [t for t in tugas_list if t["matkul"].lower() == matkul.lower()]

        if not tugas_list:
            await interaction.response.send_message(
                f"📭 Tidak ada tugas untuk {kelas}" + (f" ({matkul})" if matkul else "")
            )
            return

        pesan = f"📚 Daftar tugas {kelas}"
        if matkul:
            pesan += f" - {matkul}"
        pesan += ":\n\n"

        for t in tugas_list:
            pesan += f"🔹 {t['nama']} ({t['matkul']}) - deadline {t['deadline']}\n"

        await interaction.response.send_message(pesan)

    # ====== REMINDER OTOMATIS ======
    @tasks.loop(minutes=1)
    async def reminder(self):
        now = datetime.now(pytz.timezone("Asia/Jakarta")).date()
        data = load_tugas()

        for kelas, content in data.items():
            for t in content["tugas"]:
                deadline = datetime.strptime(t["deadline"], "%Y-%m-%d").date()
                days_left = (deadline - now).days

                if days_left in [1, 2, 3]:
                    channel = self.bot.get_channel(t["channel_id"])
                    if channel:
                        await channel.send(
                            f"⏰ Reminder H-{days_left}!\n"
                            f"Kelas {kelas} → Tugas **{t['nama']} ({t['matkul']})** deadline {t['deadline']}"
                        )

    @reminder.before_loop
    async def before_reminder(self):
        await self.bot.wait_until_ready()


async def setup(bot: commands.Bot):
    await bot.add_cog(SyntaxCommand(bot))
