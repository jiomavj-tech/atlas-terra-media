"""Lugares de Beleriand (Primeira Era) em coordenadas do mapa 3D de Beleriand (0..1 em largura e altura).
As posições seguem, de um lugar para o outro, o mapa de Beleriand do livro O Silmarillion; o desenho é do Atlas.
Usado pelo gerador do relevo (desenhar_beleriand.py) e pelo integrador (integrar_beleriand.py)."""
MW, MH = 800, 760
# chave: (u, v)
P = {
 'Thangorodrim': (0.480, 0.068), 'Angband': (0.480, 0.098), 'EredEngrin': (0.70, 0.030),
 'Anfauglith': (0.515, 0.150), 'Lothlann': (0.770, 0.130), 'Himring': (0.672, 0.225), 'PassoMaglor': (0.800, 0.200),
 'Aglon': (0.6231, 0.2276), 'Dorthonion': (0.520, 0.245), 'Aeluin': (0.570, 0.252), 'EredGorgoroth': (0.535, 0.322),
 'NanDungortheb': (0.540, 0.352), 'Hithlum': (0.270, 0.110), 'Mithrim': (0.272, 0.150), 'DorLomin': (0.195, 0.228),
 'EredWethrin': (0.330, 0.205), 'EredLomin': (0.140, 0.110), 'Lammoth': (0.075, 0.100), 'Drengist': (0.090, 0.172),
 'Helcaraxe': (0.030, 0.035), 'Nevrast': (0.090, 0.255), 'Vinyamar': (0.0463, 0.2987), 'Taras': (0.030, 0.320),
 'EithelSirion': (0.352, 0.250), 'TolSirion': (0.398, 0.290), 'PassoSirion': (0.385, 0.272), 'Gondolin': (0.355, 0.360),
 'Echoriath': (0.330, 0.335), 'Dimbar': (0.452, 0.375), 'Ivrin': (0.250, 0.352), 'Brethil': (0.395, 0.470),
 'TravessiaTeiglin': (0.346, 0.4187), 'CabedEnAras': (0.392, 0.475), 'Doriath': (0.560, 0.430), 'Menegroth': (0.545, 0.492),
 'Neldoreth': (0.500, 0.420), 'Region': (0.590, 0.535), 'NanElmoth': (0.668, 0.510), 'Estolad': (0.715, 0.600),
 'AelinUial': (0.452, 0.612), 'TalathDirnen': (0.315, 0.480), 'AmonRudh': (0.355, 0.555), 'Nargothrond': (0.276, 0.585),
 'TaurEnFaroth': (0.232, 0.555), 'Falas': (0.085, 0.560), 'Brithombar': (0.0748, 0.5208), 'Eglarest': (0.0835, 0.6271),
 'BaradNimras': (0.0844, 0.6789), 'Andram': (0.560, 0.668), 'AmonEreb': (0.735, 0.672), 'NanTathren': (0.418, 0.770),
 'BocasSirion': (0.4175, 0.867), 'Balar': (0.282, 0.920), 'BaiaBalar': (0.300, 0.820), 'TaurImDuinath': (0.610, 0.790),
 'Ossiriand': (0.860, 0.600), 'SarnAthrad': (0.7898, 0.4737), 'TolGalen': (0.8789, 0.7829), 'Thargelion': (0.850, 0.320),
 'Helevorn': (0.8825, 0.2789), 'Rerir': (0.885, 0.205), 'EredLuin': (0.945, 0.560), 'Belegost': (0.9506, 0.3605),
 'Nogrod': (0.9675, 0.475), 'Dolmed': (0.940, 0.415), 'Arvernien': (0.345, 0.835),
 # Gondolin de perto
 'PonteMenegroth': (0.5404, 0.492), 'PortasSirion': (0.4562, 0.6704), 'Hirilorn': (0.4888, 0.4079), 'PortasNargothrond': (0.2741, 0.5838), 'Tumladen': (0.3413, 0.3692), 'AmonGwareth': (0.355, 0.3674), 'TorreRei': (0.3557, 0.3595), 'SetePortoes': (0.3346, 0.3386), 'Arossiach': (0.6369, 0.4237), 'Brithiach': (0.4138, 0.3947), 'Losgar': (0.07, 0.1697), 'HaudhEnNdengin': (0.5, 0.1605), 'AmonEthir': (0.29, 0.5882), 'CasaHurin': (0.21, 0.2526), 'EphelBrandir': (0.395, 0.4592),
}
