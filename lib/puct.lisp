; lib/puct.wsm - PUCT/MCTS reference for chess-lisp-zero
; Main loader - loads all PUCT modules in order

(load "lib/puct/nodes.lisp")
(load "lib/puct/selection.lisp")
(load "lib/puct/expansion.lisp")
(load "lib/puct/evaluation.lisp")
(load "lib/puct/backup.lisp")
(load "lib/puct/search.lisp")

;; ============================================================
;; Main entry point
;; ============================================================

(def mcts-move
  (lambda (position num-simulations)
    (best-move (mcts-search position num-simulations default-evaluator 1.414))))

(quote ())
