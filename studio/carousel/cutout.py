import cv2, numpy as np, sys
for s in sys.argv[1:]:
    im = cv2.imread(f'/home/claude/car/gen/raw/{s}.png')
    h, w = im.shape[:2]
    lab = im.astype(np.int16)
    # near-white background candidates
    white = (np.min(im, axis=2) > (228 if s=="institutes" else 168)) & ((np.max(im,axis=2)-np.min(im,axis=2)) < 26)
    # connected to border
    m = white.astype(np.uint8)
    ff = np.zeros((h+2, w+2), np.uint8)
    bg = np.zeros((h, w), np.uint8)
    num, lbl = cv2.connectedComponents(m)
    border = set(np.unique(np.concatenate([lbl[0], lbl[-1], lbl[:,0], lbl[:,-1]]))) - {0}
    for b in border: bg[lbl == b] = 1
    # grabcut refine
    gc = np.where(bg == 1, cv2.GC_BGD, cv2.GC_PR_FGD).astype(np.uint8)
    er = cv2.erode((1-bg).astype(np.uint8), np.ones((25,25),np.uint8))
    gc[er == 1] = cv2.GC_FGD
    small = cv2.resize(im, (w//2, h//2)); gs = cv2.resize(gc, (w//2, h//2), interpolation=cv2.INTER_NEAREST)
    bgd = np.zeros((1,65)); fgd = np.zeros((1,65))
    cv2.grabCut(small, gs, None, bgd, fgd, 3, cv2.GC_INIT_WITH_MASK)
    fg = np.where((gs == cv2.GC_FGD) | (gs == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    fg = cv2.resize(fg, (w, h), interpolation=cv2.INTER_LINEAR)
    # keep largest components
    n, l2, st, _ = cv2.connectedComponentsWithStats((fg > 127).astype(np.uint8))
    keep = np.zeros_like(fg)
    areas = sorted([(st[i,4], i) for i in range(1, n)], reverse=True)
    for a, i in areas:
        if a > 0.01 * h * w or a == areas[0][0]: keep[l2 == i] = 255
    if s in ('video-first','manufacturers'):
        w2 = (np.min(im, axis=2) > 215) & ((np.max(im,axis=2)-np.min(im,axis=2)) < 20)
        keep[cv2.dilate(w2.astype(np.uint8), np.ones((3,3),np.uint8)) == 1] = 0
    keep = cv2.GaussianBlur(keep, (5,5), 0)
    rgba = cv2.cvtColor(im, cv2.COLOR_BGR2BGRA); rgba[:,:,3] = keep
    ys, xs = np.where(keep > 10)
    rgba = rgba[ys.min():ys.max()+1, xs.min():xs.max()+1]
    cv2.imwrite(f'/home/claude/car/gen/cut/{s}.png', rgba)
    print(s, rgba.shape)
