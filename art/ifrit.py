"""伊弗利特：低伏前撲的赤紅火龍。身體很短、肩胛高高隆起是全身最高點，背上一排排疊過去的稜角硬甲；頭小、壓低往前伸，兩根大角從後腦拱過頭頂；
肩頭罩一片橄欖形的大殼，肩胛長出一對像手臂的背刺，前臂往肘後長成骨刺、大手長爪；四肢是灰褐的筋肉，跟紅色的背甲、肩甲、大腿對比；尾巴一節節甲珠，末端一根彎下來的骨刺。"""
from ifrit_rig import *
import ifrit_body, ifrit_limbs, ifrit_head

H = 0.026; VIEW = ((0, 3.6, -1.0), 20); MIRROR = True      # 左右共用貼圖：建模左右對稱，前後錯開的站姿由動作擺
s, g = Sculpt(), Sculpt(); ifrit_body.build(s); ifrit_limbs.build(s); ifrit_head.build(g)
PIECES = [(s, 1), (g, 0.5)]


def surface(h):
    gain = lambda c: 1 + 0.25 * smooth(3.6, 4.5, c[:, 1]) * smooth(-1.2, -0.4, c[:, 2]) - 0.25 * smooth(-2.4, -3.2, c[:, 2])      # 上半身清楚一點，尾巴省一點
    return [part(s, h, NAMES, push(1.0), look(1.0), 16500, 0.06, gain, pieces, sharp=('skin', 'sinew'), gain=0.9, limit=0.035, soft=0.015), part(g, h * 0.46, NAMES, push(2.0), look(2.0), 6100, 0.03, lambda c: np.full(len(c), 1.5), sharp=None, soft=0.01, bone_soft=0.04)]
