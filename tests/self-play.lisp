(load "lib/chess.lisp")
(load "lib/fen.lisp")
(load "lib/neural-contract.lisp")
(load "lib/evaluation.lisp")
(load "lib/puct.lisp")
(load "lib/self-play.lisp")

(def self-play-assert
  (lambda (name condition)
    (cond (condition (print (list name (quote PASS))))
          (t (error (string-append "self-play contract failed: "
                     (symbol->string name)))))))

(def self-play-policy-sum
  (lambda (policy total)
    (cond ((atom policy) total)
          (t (self-play-policy-sum (cdr policy) (+ total (second (car policy))))))))

(def initial (chess-initial-position))
(def root (puct-node initial chess-empty 1))
(def child-a (puct-node initial (chess-move 1 16) (/ 1 2)))
(def child-b (puct-node initial (chess-move 1 18) (/ 1 2)))
(vector-set! child-a puct-visits-field 3)
(vector-set! child-b puct-visits-field 1)
(vector-set! root puct-children-field (list child-a child-b))
(def example (self-play-example-from-root initial root 1))

(self-play-assert (quote planes-size)
  (= (vector-length (vector-ref example self-play-planes-field)) 1152))
(self-play-assert (quote legal-policy-size)
  (= (length (vector-ref example self-play-policy-field)) 2))
(self-play-assert (quote policy-normalized)
  (= (self-play-policy-sum
       (vector-ref example self-play-policy-field) 0) 1))
(self-play-assert (quote first-index-in-vocabulary)
  (let ((index (car (car (vector-ref example self-play-policy-field)))))
    (and (>= index 0) (< index 1968))))
(self-play-assert (quote outcome-unset-before-terminal)
  (eq (vector-ref example self-play-outcome-field) chess-empty))

(def black-example
  (self-play-record
    (chess-position (chess-position-board initial) (quote black)
      (chess-position-castling initial) chess-empty 0 1)
    (quote ())))
(def records (list example black-example))
(def finalized (self-play-finalize! records (quote white)))
(self-play-assert (quote finalize-returns-records) (= (length finalized) 2))
(self-play-assert (quote white-win-target)
  (= (vector-ref example self-play-outcome-field) 1))
(self-play-assert (quote black-loss-target)
  (= (vector-ref black-example self-play-outcome-field) -1))
(self-play-finalize! records (quote draw))
(self-play-assert (quote draw-target-white)
  (= (vector-ref example self-play-outcome-field) 0))
(self-play-assert (quote draw-target-black)
  (= (vector-ref black-example self-play-outcome-field) 0))

; One real bounded ply: authoritative legal expansion, PUCT selection,
; state transition, record creation, then explicit max-ply draw finalization.
(def bounded-board (make-vector 64))
(vector-set! bounded-board 4 (quote wk))
(vector-set! bounded-board 60 (quote bk))
(def bounded-position
  (chess-position bounded-board (quote white) chess-empty chess-empty 0 1))
(def bounded-game
  (self-play-game bounded-position 1 2 1 puct-material-evaluator 1))
(self-play-assert (quote bounded-game-one-record) (= (length bounded-game) 1))
(self-play-assert (quote bounded-game-policy-normalized)
  (= (self-play-policy-sum
       (vector-ref (car bounded-game) self-play-policy-field) 0) 1))
(self-play-assert (quote bounded-game-max-ply-draw)
  (= (vector-ref (car bounded-game) self-play-outcome-field) 0))

; The neural-prior seam reaches the recorded training target, not only the
; internal tree.  With two simulations, the preferred legal move receives the
; sole child visit and therefore probability 1 in pi.
(def bounded-preferred-move (car (chess-legal-moves bounded-position)))
(def bounded-prior-weights
  (lambda (moves)
    (cond ((atom moves) (quote ()))
          (t (cons (cond ((equal? (car moves) bounded-preferred-move) 9) (t 1))
               (bounded-prior-weights (cdr moves)))))))
(def bounded-prior-provider
  (lambda (position moves) (bounded-prior-weights moves)))
(def bounded-prior-game
  (self-play-game-with-priors bounded-position 1 2 1 puct-material-evaluator
    bounded-prior-provider 1))
(def bounded-preferred-index
  (chess-policy-move-index bounded-position bounded-preferred-move))
(def bounded-prior-policy
  (vector-ref (car bounded-prior-game) self-play-policy-field))
(self-play-assert (quote injected-prior-records-preferred-index)
  (and (= (length bounded-prior-policy) (length (chess-legal-moves bounded-position)))
       (= (car (car bounded-prior-policy)) bounded-preferred-index)
       (= (second (car bounded-prior-policy)) 1)))

(print (quote CHESS-SELF-PLAY-CONTRACT-PASS))
