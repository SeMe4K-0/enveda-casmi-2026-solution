from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT = Path(__file__).parent / "img"
BG="#0e1220"; PANEL="#141b2d"; GRID="#2a364f"; INK="#eef3fc"; MUTED="#b7c3d6"; BLUE="#60a5fa"; MINT="#31cf9b"; PURPLE="#ffc329"; RED="#fb7185"; CYAN="#22cde3"
plt.rcParams.update({"font.family":"DejaVu Sans","savefig.facecolor":BG})

def canvas(title, sub, figsize=(12,5)):
    fig=plt.figure(figsize=figsize,facecolor=BG)
    ax=fig.add_axes([0,0,1,1]); ax.set(xlim=(0,12),ylim=(0,5)); ax.axis("off")
    ax.text(.45,4.55,title,fontsize=23,weight="bold",color=INK,va="center")
    ax.text(.45,4.12,sub,fontsize=11,color=MUTED,va="center")
    return fig,ax

def box(ax,x,y,w,h,tag,title,body,color):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.035,rounding_size=0.018",fc=PANEL,ec=color,lw=1.9))
    ax.text(x+.2,y+h-.29,tag,fontsize=9,weight="bold",color=color,va="center")
    ax.text(x+.2,y+h-.7,title,fontsize=12,weight="bold",color=INK,va="center")
    ax.text(x+.2,y+h-1.09,body,fontsize=9.6,color=MUTED,va="top",linespacing=1.55)
def arrow(ax,x1,y1,x2,y2):
    ax.add_patch(FancyArrowPatch((x1,y1),(x2,y2),arrowstyle="-|>",mutation_scale=12,lw=1.6,color=MUTED))
def save(fig,name):
    fig.savefig(OUT/(name+".png"),dpi=170)
    fig.savefig(OUT/(name+".svg"))
    plt.close(fig)

fig,ax=canvas("From spectrum to top 25","Enveda CASMI 2026  /  Shared pipeline used by both selected notebooks")
labels=[
("01  UPSTREAM","Retrieve candidates","V66AG candidate pool\nReference spectra\nMolecular catalogs",BLUE),
("02  TEAM ADDITION","Propose analogs","One-step structural edits\nLightGBM scores analogs\nNo direct rank-1 promotion",MINT),
("03  TEAM ADDITION","Fuse rank evidence","8 team scores, 4 external\nGuarded agreement bonus\nProtect strong library hits",MINT),
("04  BRANCH","Finalize the list","Different late rerankers\nDeduplicate by scoring ID\nReturn top 25",PURPLE)]
for i,(tag,title,body,color) in enumerate(labels):
    x=.45+i*2.83
    box(ax,x,1.47,2.60,1.88,tag,title,body,color)
    if i<3: arrow(ax,x+2.61,2.47,x+2.83,2.47)
save(fig,"01_shared_pipeline")

fig,ax=canvas("Where the finalists diverged","Both selected v1 notebooks displayed 0.547 public and 0.379 private MRR@25.")
box(ax,.46,1.46,3.00,1.90,"SHARED INPUT","Common ranked pool","Same retrieval and score fusion\nBefore the late overlays",BLUE)
box(ax,4.10,2.39,7.44,1.18,"A  /  ISOCROSS TAIL3","IsoCross + RR-NP Quad → rerank positions 3–25","",MINT)
ax.text(4.30,2.60,"Preserve positions 1–2 and protect strong library hits.",fontsize=9.7,color=MUTED)
box(ax,4.10,.77,7.44,1.18,"B  /  RR–FIORA–APEXREF","Restricted RR + conservative FIORA → APEXREF lookup","",PURPLE)
ax.text(4.30,.98,"Allow a rank-1 change only under the external-reference gates.",fontsize=9.7,color=MUTED)
arrow(ax,3.50,2.55,4.03,2.95);arrow(ax,3.50,2.16,4.03,1.33)
save(fig,"02_finalist_branches")

fig,header=canvas("One ranker, opposite validation results","Paired comparison against the RR baseline on fixed candidate pools.")
ax=fig.add_axes([.29,.21,.65,.49]);ax.set_facecolor(PANEL);ax.set_axisbelow(True);ax.grid(axis="x",color=GRID,linewidth=.7)
values=[.0147,-.0139]
ax.barh([1,0],values,height=.36,color=[MINT,RED])
ax.axvline(0,color=MUTED,lw=1.2)
ax.set_yticks([1,0],["Tuning set · 240 cases","New structures · 137 cases"])
ax.set_xlim(-.021,.021);ax.set_xticks([-.02,-.01,0,.01,.02])
ax.set_xticklabels(["−0.02","−0.01","0","+0.01","+0.02"])
ax.tick_params(axis="both",length=0,labelcolor=MUTED,labelsize=10)
for spine in ax.spines.values(): spine.set_color(GRID)
for y,v in zip([1,0],values):
    ax.text(v+(.0008 if v>0 else -.0008),y,("+" if v>0 else "−")+f"{abs(v):.4f}",va="center",ha="left" if v>0 else "right",weight="bold",color=INK,fontsize=11)
ax.set_xlabel("Change in local MRR",color=MUTED,labelpad=10)
save(fig,"03_validation_reversal")

fig,ax=canvas("Coverage before ranking","One local diagnostic: 118 misses in a panel of structures absent from training.")
box(ax,.46,1.35,5.30,2.1,"24 / 118 MISSES","Correct structure in the candidate pool","Ranking problem: the answer was already available,\nbut scoring or reranking did not place it high enough.",MINT)
box(ax,6.20,1.35,5.35,2.1,"94 / 118 MISSES","Correct structure outside the pool","Retrieval problem: a ranker cannot recover\na structure that never entered the pool.",RED)
save(fig,"04_coverage_vs_ranking")

fig,ax=canvas("What the late rankers protect","Leader protection by notebook stage")
box(ax,.47,1.66,3.38,1.82,"ITER17 · SHARED","Skip the existing leader","Fuse evidence in ranks 2–25.\nShield strong library hits.",BLUE)
box(ax,4.30,1.66,3.38,1.82,"TAIL3 · BRANCH A","Lock ranks 1 and 2","Rerank groups with the same formula.\nKeep known-connectivity slots fixed.",MINT)
box(ax,8.13,1.66,3.42,1.82,"APEXREF · BRANCH B","Gate rank-1 updates","Require strong external evidence.\nProtect earlier library-led updates.",PURPLE)
save(fig,"05_rank_protection")

fig,ax=canvas("Why we kept several validation panels","Local MRR on fixed candidate pools")
panels=["Tuning set · 240","timsTOF · 226","Separate holdout · 600","New structures · 137"]
values=[[.7254,.7348,.7401],[.7264,.7272,.7277],[.7561,.7577,.7519],[.4904,.4846,.4764]]
x=[.55,7.15,8.91,10.65]
for xx,t in zip(x,["VALIDATION PANEL","RR","ENS2","S6"]):
    ax.text(xx,3.42,t,color=BLUE,weight="bold",fontsize=10,ha="left" if xx<1 else "center")
for i,(panel,row) in enumerate(zip(panels,values)):
    y=2.98-i*.57
    ax.add_patch(FancyBboxPatch((.46,y-.21),11.10,.44,boxstyle="round,pad=0.01,rounding_size=0.025",fc=PANEL,ec=GRID))
    ax.text(x[0],y,panel,color=INK,va="center",fontsize=11)
    for xx,v in zip(x[1:],row):
        winner=v==max(row)
        ax.text(xx,y,f"{v:.4f}",color=MINT if winner else MUTED,weight="bold" if winner else "normal",va="center",ha="center",fontsize=11)
save(fig,"06_validation_panels")

fig,ax=canvas("Why the top of the list matters","Illustrative scores for a single query")
examples=[("01","Correct at rank 1","1 / 1 = 1.000",MINT),("02","Correct at rank 2","1 / 2 = 0.500",BLUE),("25","Correct at rank 25","1 / 25 = 0.040",PURPLE),("—","No match in top 25","0.000",RED)]
for i,(tag,title,body,color) in enumerate(examples):
    box(ax,.45+i*2.83,1.60,2.60,1.7,"RANK "+tag,title,body,color)
save(fig,"07_metric_example")
