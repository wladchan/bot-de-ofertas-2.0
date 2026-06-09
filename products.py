# Lista de Categorias e Termos para o ScannerChan

# Palavras que indicam PRODUTO NOVO (Severo - para banir anúncios intrusos)
BLACKLIST_NOVOS = [
    'novo', 'nova', 'lacrado', 'lacrada', 'sealed', 'nota fiscal', 'loja oficial', 
    'garantia de fabrica', 'garantia 1 ano', 'envio full', 'pronta entrega', 
    'revenda autorizada', 'na caixa lacrado', 'zero km', 'nunca usado', 
    'outlet', 'showroom', 'vitrine', 'open box', 'reembalado'
]

# --- CATEGORIAS EXPANDIDAS (Super Lista) ---
CATEGORIAS_BUSCA = [
    # APPLE & SMARTPHONES PREMIUM
    'iphone 11 128gb', 'iphone 12 64gb', 'iphone 12 pro', 'iphone 13', 'iphone 13 pro', 'iphone 14', 'iphone 14 pro',
    'samsung s20 fe', 'samsung s21 fe', 'samsung s22', 'samsung s23 ultra', 'galaxy z flip 4', 'galaxy z fold 3',
    'xiaomi 12', 'xiaomi 13', 'poco f3', 'poco f5', 'poco x5 pro', 'realme gt 2', 'asus rog phone 5',
    'ipad 9', 'ipad 10', 'ipad air 5', 'ipad pro m1', 'ipad mini 6', 
    'macbook air m1', 'macbook air m2', 'macbook pro m1', 'macbook pro m2',

    # GAMES & CONSOLES
    'ps5 mídia física', 'ps5 digital', 'ps4 pro 1tb', 'ps4 slim 1tb', 'controle dualsense',
    'xbox series s', 'xbox series x', 'xbox one x', 'controle xbox series',
    'nintendo switch oled', 'nintendo switch v2', 'nintendo switch lite', 'pro controller switch',
    'steam deck 64gb', 'steam deck 256gb', 'asus rog ally',
    '3ds xl desbloqueado', 'ps vita desbloqueado', 'psp 3000', 'game boy advance sp', 'new 3ds xl',
    'cartucho mario', 'cartucho zelda', 'cartucho pokemon', 'everdrive', 'nintendo 64',

    # HARDWARE & PC GAMER
    'rtx 3060 12gb', 'rtx 3060 ti', 'rtx 3070', 'rtx 3080', 'rtx 4060', 'rtx 4070', 'rtx 4070 ti',
    'rx 6600', 'rx 6700 xt', 'rx 7600', 'gtx 1660 super',
    'ryzen 5 5600', 'ryzen 7 5700x', 'ryzen 7 5800x3d', 'i5 12400f', 'i5 13600k', 'i7 12700k',
    'placa mãe b550', 'placa mãe z690', 'memoria ram ddr4 16gb', 'memoria ram ddr5 32gb',
    'monitor 144hz ips', 'monitor 240hz', 'monitor 4k dell', 'monitor ultrawide lg', 'gabinete gamer vidro',
    
    # FOTOGRAFIA & DRONES
    'canon sl3', 'canon t7i', 'canon r10', 'canon r50', 'canon 5d mark iii', 'canon 6d mark ii',
    'sony a6400', 'sony a7 iii', 'sony a7c', 'sony zv-e10',
    'fujifilm x-t30', 'fujifilm x-t3', 'fujifilm x-s10',
    'lente canon 50mm stm', 'lente sigma 18-35mm', 'lente sony 50mm',
    'dji mini 2 combo', 'dji mini 3', 'dji air 2s', 'dji avata', 'dji mavic air 2',
    'gopro hero 9 black', 'gopro hero 10', 'gopro hero 11', 'insta360 x3',

    # ÁUDIO & MÚSICA
    'guitarra fender stratocaster mexicana', 'guitarra gibson studio', 'guitarra prs se', 'guitarra epiphone standard',
    'baixo fender jazz bass', 'baixo music man', 'violão taylor gs mini', 'violão martin',
    'pedaleira boss gt-1', 'pedaleira zoom g5n', 'pedaleira pod go', 'pedal strymon',
    'teclado nord', 'teclado yamaha p125', 'korg minilogue', 'sintetizador roland',
    'caixa som jbl partybox 310', 'jbl boombox 3', 'caixa bose s1 pro',
    'interface de audio focusrite', 'microfone shure sm7b', 'microfone sennheiser e835',

    # TV & HOME CINEMA
    'smart tv oled lg c1', 'smart tv oled lg c2', 'smart tv neo qled samsung', 'tv 55 4k 120hz',
    'soundbar jbl 5.1', 'soundbar samsung q800', 'projetor 4k', 'apple tv 4k', 'fire tv stick 4k',

    # ELETRODOMÉSTICOS PREMIUM
    'robô aspirador roborock', 'robô aspirador kabum smart 700', 'robô aspirador xiaomi',
    'cafeteira nespresso creatista', 'cafeteira breville', 'moedor de café elétrico',
    'air fryer oven', 'batedeira kitchenaid', 'liquidificador osterizer',
    'adega climatizada 12 garrafas',
    
    # FERRAMENTAS & HOBBY
    'parafusadeira dewalt', 'parafusadeira makita 18v', 'serra circular makita', 'tupia makita',
    'compressor de ar 24l', 'lavadora de alta pressão karcher k3', 'maleta ferramentas gedore',
    'jogo chave catraca',
    
    # ESPORTES & BIKE
    'bicicleta oggi 7.0', 'bicicleta caloi expert', 'bicicleta sense fun', 'bicicleta speed',
    'rolo de treino bike', 'garmin forerunner 245', 'garmin fenix 6', 'apple watch ultra',
    'kimono jiu jitsu', 'prancha de surf', 'raquete beach tennis carbono',
    
    # --- ULTRA COLECIONÁVEIS & RARIDADES (Expandido) ---
    'funko pop raro', 'funko pop chase', 'action figure hot toys', 'action figure iron studios',
    'estátua side show', 'cloth myth ex', 'lego star wars ucs', 'lego técnicas',
    'cartas magic the gathering commander', 'lote cartas pokemon gx',
    
    # RETRO GAMES & CONSOLES
    'playstation 1 fat', 'nintendo 64 completo', 'super nintendo caixa', 'mega drive tectoy',
    'sega saturn', 'dreamcast', 'neo geo aes', 'gamecube', 'game boy original', 'game boy light',
    'atari 2600 madeira', 'telejogo philco', 'odyssey philips',
    
    # BRINQUEDOS ANTIGOS (BRASIL)
    'comandos em ação estrela', 'boneco falcon estrela', 'fofão boneco antigo', 
    'pogobol estrela', 'aquaplay estrela', 'jamanta comando eletrônico', 'max steel antigo',
    'barbie antiga caixa', 'susi estrela antiga', 'caminhão arpra',
    
    # NUMISMÁTICA & FILATELIA
    'moeda 960 réis', 'moeda dobrão', 'moeda ouro brasil império', 'nota 500 cruzados novos', 
    'moeda prata antiga', 'coleção selos brasil império', 'olho de boi selo',
    
    # RELÓGIOS & JÓIAS VINTAGE
    'relógio omega antigo', 'relógio rolex antigo', 'relógio patek philippe', 
    'relógio universal geneve', 'relógio cartier santos', 'relógio cuco floresta negra',
    'caneta tinteiro parker 51', 'caneta montblanc meisterstuck', 'isqueiro dupont ouro',
    
    # MÚSICA & VINIL RARO
    'vinil beatles mono', 'vinil pink floyd original', 'vinil tim maia racional', 
    'vinil roberto carlos 1961', 'vinil novos baianos acabou chorare', 'fita k7 rara',
    'walkman sony wm', 'discman sony', 'som 3 em 1 gradiente',
    
    # MOBILIÁRIO & DECORAÇÃO VINTAGE
    'poltrona mole sergio rodrigues', 'cadeira paulistano', 'mesa jacarandá', 
    'luminária escandinava', 'cristaleira antiga', 'espelho bisotado antigo',
    'tapete persa antigo', 'aparelho jantar limoges', 'faqueiro prata christofle',
    'escultura bronze antiga', 'arte sacra madeira', 'imagem santo madeira',
    
    # CURIOSIDADES & HISTÓRIA
    'máquina de escrever remington', 'máquina fotográfica leica', 'câmera rolleiflex',
    'telescópio antigo', 'microscópio antigo brass', 'bússola antiga', 'sextante marítimo',
    'capacete militar antigo', 'espada antiga', 'medalha militar', 'jornal antigo histórico',
    'livro primeira edição', 'mapa antigo original',
    # ARTE BRASILEIRA & NORDESTE
    'xilogravura j borges', 'escultura brennand', 'quadro francisco brennand', 'arte popular mestre vitalino',
    'garrfa areia colorida antiga', 'rede dormir antiga', 'renda renascença toalha',

    # CRISTAIS & PRATARIA
    'vaso cristal murano', 'centro mesa murano', 'faqueiro prata 90', 'faqueiro christofle',
    'baixela prata antiga', 'bandeja prata antiga', 'samovar antigo', 'castiçal prata',
    'aparelho jantar schmidt antigo', 'porcelana real', 'xícara sèvres', 'vaso gallé',

    # MOBILIÁRIO CLÁSSICO
    'cadeira thonet original', 'mesa saarinen marmore', 'poltrona charles eames original',
    'biombo antigo', 'penteadeira antiga madeira', 'banco madeira nobre',
    
    # BRINQUEDOS & CURIOSIDADES EXTRAS
    'autorama estrela', 'ferrorama estrela', 'genius estrela', 'banco imobiliário antigo',
    'playmobil geobra antigo', 'lego castelo antigo', 'lego pirata antigo',
    'luneta antiga latão', 'globo terrestre antigo', 'máquina registradora antiga',
    'telefone castiçal', 'ventilador de mesa antigo metal',

    # --- EXPANSÃO: HARDWARE & ELETRÔNICOS (ENTHUSIAST) ---
    # GPUS LENDÁRIAS & WORKSTATION
    'gtx 1080 ti', 'rtx 2080 ti', 'rtx 3090', 'titan xp', 'titan rtx', 'quadro rtx',
    'rx 6900 xt', 'rx 5700 xt', 'rx 580 8gb', 'gtx 1660 super',
    
    # CPUS & MOBO HIGH-END
    'ryzen 9 5900x', 'ryzen 9 5950x', 'ryzen 7 5800x3d', 'threadripper',
    'i9 9900k', 'i9 10900k', 'i9 12900k', 'placa mãe x570', 'placa mãe z490',
    'kit xeon', 'placa mãe x99', 'memória ram ddr4 32gb',
    
    # ÁUDIO PRO & HIFI
    'receiver denon', 'receiver yamaha', 'receiver onkyo', 'receiver marantz',
    'caixa som jbl vintage', 'caixa som b&w', 'caixa som kef', 'subwoofer ativo',
    'toca discos technics', 'toca discos audio technica', 'fone sennheiser hd',
    'fone beyerdynamic', 'fone akg k', 'microfone neumann', 'interface apollo',
    
    # FOTOGRAFIA PROFISSIONAL
    'lente canon série l', 'lente sony gm', 'lente nikon z', 'lente sigma art',
    'fujifilm x100v', 'ricoh gr iii', 'canon 5d mark iv', 'sony a7s iii',
    'drone dji mavic 3', 'drone dji fpv',
    
    # RETRO COMPUTING & APPLE VINTAGE
    'macintosh classic', 'imac g3', 'ibook g4', 'macbook pro 2012', 'mac mini m1',
    'computador msx', 'amiga 500', 'commodore 64', 'zx spectrum',
    'monitor crt sony trinitron', # Raro
    
    # COMPONENTES DIVERSOS
    'fonte corsair 850w', 'fonte xpg core', 'water cooler nzxt', 'gabinete lian li'
]
