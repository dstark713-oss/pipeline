# H6 Phase 3 — Nonlinear challengers

- Processing version: 2026-12-14-mox-working-saturday-v5
- Panel rows: 134,840; prediction rows: 323,908; fold records: 20,704
- Runtime: 26.2 minutes

## Model-family verdict

                 model  local_passing_instrument_horizon_pairs  distinct_instruments passing_horizons  random_top5_gate family_verdict
         decision_tree                                       0                     0                              False         KILLED
hist_gradient_boosting                                       0                     0                              False         KILLED

## Local gates

                 model    instrument_id  horizon target_type  n_oos  model_log_loss  climatology_log_loss  log_loss_improvement  model_brier  climatology_brier  model_accuracy  climatology_accuracy  climatology_gate  matching_gate  robustness_gate  local_pass
         decision_tree  BRENT_FUT_YAHOO        5      binary   2507        0.698703              0.691076             -0.007627     0.252646           0.248959        0.514160              0.545672             False          False            False       False
         decision_tree  BRENT_FUT_YAHOO        5    quintile   2507        1.614745              1.609411             -0.005334     0.801800           0.799989        0.238931              0.209414             False           True            False       False
         decision_tree  BRENT_FUT_YAHOO       20      binary   2472        0.715668              0.695845             -0.019823     0.259443           0.251209        0.514968              0.557039             False          False            False       False
         decision_tree  BRENT_FUT_YAHOO       20    quintile   2472        1.688282              1.609349             -0.078933     0.819762           0.799964        0.215615              0.223706             False           True            False       False
         decision_tree     BTCUSDT_SPOT        5      binary   4198        0.736608              0.692308             -0.044300     0.267322           0.249572        0.523106              0.534064             False          False            False       False
         decision_tree     BTCUSDT_SPOT        5    quintile   4198        1.781626              1.609463             -0.172163     0.820119           0.800010        0.235588              0.180086             False           True            False       False
         decision_tree     BTCUSDT_SPOT       20      binary   4153        1.473712              0.694292             -0.779419     0.296428           0.250504        0.523236              0.542499             False          False            False       False
         decision_tree     BTCUSDT_SPOT       20    quintile   4153        2.627906              1.609326             -1.018580     0.875972           0.799955        0.187816              0.193595             False           True            False       False
         decision_tree       CNYRUB_TOM        5      binary   1073        0.724620              0.697513             -0.027107     0.262625           0.252160        0.488350              0.511650             False          False            False       False
         decision_tree       CNYRUB_TOM        5    quintile   1073        1.658103              1.609554             -0.048549     0.800946           0.800047        0.234856              0.184529             False           True            False       False
         decision_tree       CNYRUB_TOM       20      binary   1025        0.796159              0.731705             -0.064454     0.285914           0.268913        0.463415              0.414634             False          False            False       False
         decision_tree       CNYRUB_TOM       20    quintile   1025        2.360512              1.609811             -0.750701     0.846432           0.800149        0.274146              0.158049             False           True            False       False
         decision_tree COPPER_FUT_YAHOO        5      binary   2561        0.704135              0.693013             -0.011122     0.255263           0.249933        0.491605              0.502538             False          False            False       False
         decision_tree COPPER_FUT_YAHOO        5    quintile   2561        1.619584              1.609428             -0.010156     0.804086           0.799996        0.178446              0.178836             False           True            False       False
         decision_tree COPPER_FUT_YAHOO       20      binary   2450        0.695860              0.692860             -0.003000     0.251491           0.249852        0.528980              0.544082             False          False            False       False
         decision_tree COPPER_FUT_YAHOO       20    quintile   2450        1.708718              1.609494             -0.099224     0.803407           0.800023        0.195102              0.176327             False           True            False       False
         decision_tree     ETHUSDT_SPOT        5      binary   3041        0.740206              0.694265             -0.045941     0.269988           0.250557        0.492930              0.509701             False          False            False       False
         decision_tree     ETHUSDT_SPOT        5    quintile   3041        1.971085              1.609611             -0.361474     0.824022           0.800069        0.212430              0.158829             False           True            False       False
         decision_tree     ETHUSDT_SPOT       20      binary   2995        1.056760              0.702778             -0.353982     0.300090           0.254773        0.492154              0.449416             False          False            False       False
         decision_tree     ETHUSDT_SPOT       20    quintile   2995        2.655350              1.609714             -1.045636     0.893356           0.800111        0.176628              0.127880             False           True            False       False
         decision_tree   GOLD_FUT_YAHOO        5      binary   3207        0.754080              0.691413             -0.062667     0.275713           0.249133        0.473028              0.530090             False          False            False       False
         decision_tree   GOLD_FUT_YAHOO        5    quintile   3207        1.685604              1.609476             -0.076128     0.820336           0.800015        0.215154              0.194886             False           True            False       False
         decision_tree   GOLD_FUT_YAHOO       20      binary   3114        0.801319              0.699555             -0.101764     0.279936           0.253151        0.481696              0.498394             False          False            False       False
         decision_tree   GOLD_FUT_YAHOO       20    quintile   3114        2.338867              1.609345             -0.729522     0.857701           0.799963        0.196211              0.175658             False           True            False       False
         decision_tree            IMOEX        5      binary   2254        0.691746              0.688157             -0.003589     0.249126           0.247507        0.542591              0.557232             False          False            False       False
         decision_tree            IMOEX        5    quintile   2254        1.591666              1.609543              0.017878     0.787802           0.800042        0.270630              0.141083             False           True             True       False
         decision_tree            IMOEX       20      binary   2104        0.677883              0.669430             -0.008453     0.241818           0.238223        0.601711              0.616920             False          False            False       False
         decision_tree            IMOEX       20    quintile   2104        1.572598              1.609535              0.036937     0.787560           0.800039        0.282319              0.108365             False           True             True       False
         decision_tree  NASDAQ100_INDEX        5      binary   9018        0.711838              0.682594             -0.029244     0.257094           0.244739        0.551009              0.574961             False          False            False       False
         decision_tree  NASDAQ100_INDEX        5    quintile   9018        1.631363              1.609460             -0.021903     0.793279           0.800009        0.268907              0.183855             False           True            False       False
         decision_tree  NASDAQ100_INDEX       20      binary   9003        0.829428              0.664698             -0.164730     0.261997           0.235874        0.592247              0.624792             False          False            False       False
         decision_tree  NASDAQ100_INDEX       20    quintile   9003        1.935388              1.609454             -0.325935     0.818969           0.800006        0.248362              0.192380             False           True             True       False
         decision_tree             RGBI        5      binary   4907        0.704259              0.695982             -0.008277     0.254703           0.251397        0.531078              0.514571             False          False             True       False
         decision_tree             RGBI        5    quintile   4907        1.599359              1.609515              0.010156     0.786224           0.800031        0.272672              0.237620             False           True             True       False
         decision_tree             RGBI       20      binary   4473        0.726583              0.701391             -0.025192     0.262960           0.253941        0.526269              0.525822             False          False            False       False
         decision_tree             RGBI       20    quintile   4473        2.117103              1.609482             -0.507621     0.829789           0.800018        0.238766              0.262464             False           True            False       False
         decision_tree      SP500_INDEX        5      binary   8210        0.703963              0.682833             -0.021129     0.253552           0.244859        0.551888              0.574056             False          False            False       False
         decision_tree      SP500_INDEX        5    quintile   8210        1.587528              1.609446              0.021918     0.791381           0.800003        0.264799              0.203410             False           True            False       False
         decision_tree      SP500_INDEX       20      binary   8212        0.934080              0.661137             -0.272943     0.259502           0.234142        0.609717              0.629566             False          False            False       False
         decision_tree      SP500_INDEX       20    quintile   8212        1.808204              1.609456             -0.198748     0.813329           0.800007        0.255358              0.215416             False           True             True       False
hist_gradient_boosting  BRENT_FUT_YAHOO        5      binary   2507        0.696108              0.691076             -0.005032     0.251406           0.248959        0.514559              0.545672             False          False            False       False
hist_gradient_boosting  BRENT_FUT_YAHOO        5    quintile   2507        1.617677              1.609411             -0.008265     0.804242           0.799989        0.221380              0.209414             False           True            False       False
hist_gradient_boosting  BRENT_FUT_YAHOO       20      binary   2472        0.712848              0.695845             -0.017003     0.258293           0.251209        0.538026              0.557039             False          False            False       False
hist_gradient_boosting  BRENT_FUT_YAHOO       20    quintile   2472        1.694874              1.609349             -0.085525     0.831824           0.799964        0.209142              0.223706             False           True            False       False
hist_gradient_boosting     BTCUSDT_SPOT        5      binary   4198        0.720184              0.692308             -0.027876     0.261246           0.249572        0.524535              0.534064             False          False            False       False
hist_gradient_boosting     BTCUSDT_SPOT        5    quintile   4198        1.694771              1.609463             -0.085308     0.830864           0.800010        0.244640              0.180086             False           True            False       False
hist_gradient_boosting     BTCUSDT_SPOT       20      binary   4153        0.799401              0.694292             -0.105108     0.284053           0.250504        0.525163              0.542499             False          False            False       False
hist_gradient_boosting     BTCUSDT_SPOT       20    quintile   4153        1.850272              1.609326             -0.240945     0.879999           0.799955        0.237419              0.193595             False           True            False       False
hist_gradient_boosting       CNYRUB_TOM        5      binary   1073        0.729056              0.697513             -0.031542     0.265805           0.252160        0.501398              0.511650             False          False            False       False
hist_gradient_boosting       CNYRUB_TOM        5    quintile   1073        1.664146              1.609554             -0.054592     0.820834           0.800047        0.231128              0.184529             False           True            False       False
hist_gradient_boosting       CNYRUB_TOM       20      binary   1025        0.834055              0.731705             -0.102350     0.305537           0.268913        0.464390              0.414634             False          False            False       False
hist_gradient_boosting       CNYRUB_TOM       20    quintile   1025        1.774902              1.609811             -0.165091     0.864034           0.800149        0.242927              0.158049             False           True            False       False
hist_gradient_boosting COPPER_FUT_YAHOO        5      binary   2561        0.701780              0.693013             -0.008767     0.254210           0.249933        0.493557              0.502538             False          False            False       False
hist_gradient_boosting COPPER_FUT_YAHOO        5    quintile   2561        1.632030              1.609428             -0.022603     0.808730           0.799996        0.197970              0.178836             False           True            False       False
hist_gradient_boosting COPPER_FUT_YAHOO       20      binary   2450        0.698741              0.692860             -0.005881     0.252855           0.249852        0.499592              0.544082             False          False            False       False
hist_gradient_boosting COPPER_FUT_YAHOO       20    quintile   2450        1.663461              1.609494             -0.053967     0.820526           0.800023        0.190612              0.176327             False           True            False       False
hist_gradient_boosting     ETHUSDT_SPOT        5      binary   3041        0.740391              0.694265             -0.046126     0.270577           0.250557        0.497205              0.509701             False          False            False       False
hist_gradient_boosting     ETHUSDT_SPOT        5    quintile   3041        1.710709              1.609611             -0.101098     0.839225           0.800069        0.230845              0.158829             False           True            False       False
hist_gradient_boosting     ETHUSDT_SPOT       20      binary   2995        0.867453              0.702778             -0.164676     0.312420           0.254773        0.483806              0.449416             False          False            False       False
hist_gradient_boosting     ETHUSDT_SPOT       20    quintile   2995        1.986902              1.609714             -0.377188     0.925356           0.800111        0.193656              0.127880             False           True            False       False
hist_gradient_boosting   GOLD_FUT_YAHOO        5      binary   3207        0.734176              0.691413             -0.042764     0.268196           0.249133        0.493920              0.530090             False          False            False       False
hist_gradient_boosting   GOLD_FUT_YAHOO        5    quintile   3207        1.713737              1.609476             -0.104262     0.840657           0.800015        0.220143              0.194886             False           True            False       False
hist_gradient_boosting   GOLD_FUT_YAHOO       20      binary   3114        0.801415              0.699555             -0.101859     0.292282           0.253151        0.487155              0.498394             False          False            False       False
hist_gradient_boosting   GOLD_FUT_YAHOO       20    quintile   3114        1.858813              1.609345             -0.249468     0.889417           0.799963        0.191715              0.175658             False           True            False       False
hist_gradient_boosting            IMOEX        5      binary   2254        0.692086              0.688157             -0.003929     0.249266           0.247507        0.543922              0.557232             False          False            False       False
hist_gradient_boosting            IMOEX        5    quintile   2254        1.596236              1.609543              0.013307     0.794270           0.800042        0.269299              0.141083             False           True             True       False
hist_gradient_boosting            IMOEX       20      binary   2104        0.680287              0.669430             -0.010857     0.242823           0.238223        0.602186              0.616920             False          False            False       False
hist_gradient_boosting            IMOEX       20    quintile   2104        1.567182              1.609535              0.042353     0.784290           0.800039        0.282795              0.108365             False           True             True       False
hist_gradient_boosting  NASDAQ100_INDEX        5      binary   9018        0.711963              0.682594             -0.029368     0.257768           0.244739        0.537591              0.574961             False          False            False       False
hist_gradient_boosting  NASDAQ100_INDEX        5    quintile   9018        1.615972              1.609460             -0.006512     0.805517           0.800009        0.258927              0.183855             False           True            False       False
hist_gradient_boosting  NASDAQ100_INDEX       20      binary   9003        0.730139              0.664698             -0.065440     0.261438           0.235874        0.579140              0.624792             False          False            False       False
hist_gradient_boosting  NASDAQ100_INDEX       20    quintile   9003        1.753031              1.609454             -0.143578     0.855422           0.800006        0.226924              0.192380             False           True            False       False
hist_gradient_boosting             RGBI        5      binary   4907        0.703031              0.695982             -0.007049     0.254285           0.251397        0.531689              0.514571             False          False            False       False
hist_gradient_boosting             RGBI        5    quintile   4907        1.580742              1.609515              0.028773     0.788204           0.800031        0.273894              0.237620             False           True             True       False
hist_gradient_boosting             RGBI       20      binary   4473        0.722298              0.701391             -0.020907     0.262202           0.253941        0.538788              0.525822             False          False            False       False
hist_gradient_boosting             RGBI       20    quintile   4473        1.675975              1.609482             -0.066493     0.824380           0.800018        0.261346              0.262464             False           True            False       False
hist_gradient_boosting      SP500_INDEX        5      binary   8210        0.701505              0.682833             -0.018672     0.253273           0.244859        0.544945              0.574056             False          False            False       False
hist_gradient_boosting      SP500_INDEX        5    quintile   8210        1.604812              1.609446              0.004634     0.801194           0.800003        0.263216              0.203410             False           True             True       False
hist_gradient_boosting      SP500_INDEX       20      binary   8212        0.727855              0.661137             -0.066718     0.258682           0.234142        0.584754              0.629566             False          False            False       False
hist_gradient_boosting      SP500_INDEX       20    quintile   8212        1.734452              1.609456             -0.124996     0.843682           0.800007        0.245860              0.215416             False           True            False       False

## OOS metrics

                 model    instrument_id  horizon target_type  n_oos  model_log_loss  climatology_log_loss  log_loss_improvement  model_brier  climatology_brier  model_accuracy  climatology_accuracy
         decision_tree  BRENT_FUT_YAHOO        5      binary   2507        0.698703              0.691076             -0.007627     0.252646           0.248959        0.514160              0.545672
         decision_tree  BRENT_FUT_YAHOO        5    quintile   2507        1.614745              1.609411             -0.005334     0.801800           0.799989        0.238931              0.209414
         decision_tree  BRENT_FUT_YAHOO       20      binary   2472        0.715668              0.695845             -0.019823     0.259443           0.251209        0.514968              0.557039
         decision_tree  BRENT_FUT_YAHOO       20    quintile   2472        1.688282              1.609349             -0.078933     0.819762           0.799964        0.215615              0.223706
         decision_tree     BTCUSDT_SPOT        5      binary   4198        0.736608              0.692308             -0.044300     0.267322           0.249572        0.523106              0.534064
         decision_tree     BTCUSDT_SPOT        5    quintile   4198        1.781626              1.609463             -0.172163     0.820119           0.800010        0.235588              0.180086
         decision_tree     BTCUSDT_SPOT       20      binary   4153        1.473712              0.694292             -0.779419     0.296428           0.250504        0.523236              0.542499
         decision_tree     BTCUSDT_SPOT       20    quintile   4153        2.627906              1.609326             -1.018580     0.875972           0.799955        0.187816              0.193595
         decision_tree       CNYRUB_TOM        5      binary   1073        0.724620              0.697513             -0.027107     0.262625           0.252160        0.488350              0.511650
         decision_tree       CNYRUB_TOM        5    quintile   1073        1.658103              1.609554             -0.048549     0.800946           0.800047        0.234856              0.184529
         decision_tree       CNYRUB_TOM       20      binary   1025        0.796159              0.731705             -0.064454     0.285914           0.268913        0.463415              0.414634
         decision_tree       CNYRUB_TOM       20    quintile   1025        2.360512              1.609811             -0.750701     0.846432           0.800149        0.274146              0.158049
         decision_tree COPPER_FUT_YAHOO        5      binary   2561        0.704135              0.693013             -0.011122     0.255263           0.249933        0.491605              0.502538
         decision_tree COPPER_FUT_YAHOO        5    quintile   2561        1.619584              1.609428             -0.010156     0.804086           0.799996        0.178446              0.178836
         decision_tree COPPER_FUT_YAHOO       20      binary   2450        0.695860              0.692860             -0.003000     0.251491           0.249852        0.528980              0.544082
         decision_tree COPPER_FUT_YAHOO       20    quintile   2450        1.708718              1.609494             -0.099224     0.803407           0.800023        0.195102              0.176327
         decision_tree     ETHUSDT_SPOT        5      binary   3041        0.740206              0.694265             -0.045941     0.269988           0.250557        0.492930              0.509701
         decision_tree     ETHUSDT_SPOT        5    quintile   3041        1.971085              1.609611             -0.361474     0.824022           0.800069        0.212430              0.158829
         decision_tree     ETHUSDT_SPOT       20      binary   2995        1.056760              0.702778             -0.353982     0.300090           0.254773        0.492154              0.449416
         decision_tree     ETHUSDT_SPOT       20    quintile   2995        2.655350              1.609714             -1.045636     0.893356           0.800111        0.176628              0.127880
         decision_tree   GOLD_FUT_YAHOO        5      binary   3207        0.754080              0.691413             -0.062667     0.275713           0.249133        0.473028              0.530090
         decision_tree   GOLD_FUT_YAHOO        5    quintile   3207        1.685604              1.609476             -0.076128     0.820336           0.800015        0.215154              0.194886
         decision_tree   GOLD_FUT_YAHOO       20      binary   3114        0.801319              0.699555             -0.101764     0.279936           0.253151        0.481696              0.498394
         decision_tree   GOLD_FUT_YAHOO       20    quintile   3114        2.338867              1.609345             -0.729522     0.857701           0.799963        0.196211              0.175658
         decision_tree            IMOEX        5      binary   2254        0.691746              0.688157             -0.003589     0.249126           0.247507        0.542591              0.557232
         decision_tree            IMOEX        5    quintile   2254        1.591666              1.609543              0.017878     0.787802           0.800042        0.270630              0.141083
         decision_tree            IMOEX       20      binary   2104        0.677883              0.669430             -0.008453     0.241818           0.238223        0.601711              0.616920
         decision_tree            IMOEX       20    quintile   2104        1.572598              1.609535              0.036937     0.787560           0.800039        0.282319              0.108365
         decision_tree  NASDAQ100_INDEX        5      binary   9018        0.711838              0.682594             -0.029244     0.257094           0.244739        0.551009              0.574961
         decision_tree  NASDAQ100_INDEX        5    quintile   9018        1.631363              1.609460             -0.021903     0.793279           0.800009        0.268907              0.183855
         decision_tree  NASDAQ100_INDEX       20      binary   9003        0.829428              0.664698             -0.164730     0.261997           0.235874        0.592247              0.624792
         decision_tree  NASDAQ100_INDEX       20    quintile   9003        1.935388              1.609454             -0.325935     0.818969           0.800006        0.248362              0.192380
         decision_tree             RGBI        5      binary   4907        0.704259              0.695982             -0.008277     0.254703           0.251397        0.531078              0.514571
         decision_tree             RGBI        5    quintile   4907        1.599359              1.609515              0.010156     0.786224           0.800031        0.272672              0.237620
         decision_tree             RGBI       20      binary   4473        0.726583              0.701391             -0.025192     0.262960           0.253941        0.526269              0.525822
         decision_tree             RGBI       20    quintile   4473        2.117103              1.609482             -0.507621     0.829789           0.800018        0.238766              0.262464
         decision_tree      SP500_INDEX        5      binary   8210        0.703963              0.682833             -0.021129     0.253552           0.244859        0.551888              0.574056
         decision_tree      SP500_INDEX        5    quintile   8210        1.587528              1.609446              0.021918     0.791381           0.800003        0.264799              0.203410
         decision_tree      SP500_INDEX       20      binary   8212        0.934080              0.661137             -0.272943     0.259502           0.234142        0.609717              0.629566
         decision_tree      SP500_INDEX       20    quintile   8212        1.808204              1.609456             -0.198748     0.813329           0.800007        0.255358              0.215416
hist_gradient_boosting  BRENT_FUT_YAHOO        5      binary   2507        0.696108              0.691076             -0.005032     0.251406           0.248959        0.514559              0.545672
hist_gradient_boosting  BRENT_FUT_YAHOO        5    quintile   2507        1.617677              1.609411             -0.008265     0.804242           0.799989        0.221380              0.209414
hist_gradient_boosting  BRENT_FUT_YAHOO       20      binary   2472        0.712848              0.695845             -0.017003     0.258293           0.251209        0.538026              0.557039
hist_gradient_boosting  BRENT_FUT_YAHOO       20    quintile   2472        1.694874              1.609349             -0.085525     0.831824           0.799964        0.209142              0.223706
hist_gradient_boosting     BTCUSDT_SPOT        5      binary   4198        0.720184              0.692308             -0.027876     0.261246           0.249572        0.524535              0.534064
hist_gradient_boosting     BTCUSDT_SPOT        5    quintile   4198        1.694771              1.609463             -0.085308     0.830864           0.800010        0.244640              0.180086
hist_gradient_boosting     BTCUSDT_SPOT       20      binary   4153        0.799401              0.694292             -0.105108     0.284053           0.250504        0.525163              0.542499
hist_gradient_boosting     BTCUSDT_SPOT       20    quintile   4153        1.850272              1.609326             -0.240945     0.879999           0.799955        0.237419              0.193595
hist_gradient_boosting       CNYRUB_TOM        5      binary   1073        0.729056              0.697513             -0.031542     0.265805           0.252160        0.501398              0.511650
hist_gradient_boosting       CNYRUB_TOM        5    quintile   1073        1.664146              1.609554             -0.054592     0.820834           0.800047        0.231128              0.184529
hist_gradient_boosting       CNYRUB_TOM       20      binary   1025        0.834055              0.731705             -0.102350     0.305537           0.268913        0.464390              0.414634
hist_gradient_boosting       CNYRUB_TOM       20    quintile   1025        1.774902              1.609811             -0.165091     0.864034           0.800149        0.242927              0.158049
hist_gradient_boosting COPPER_FUT_YAHOO        5      binary   2561        0.701780              0.693013             -0.008767     0.254210           0.249933        0.493557              0.502538
hist_gradient_boosting COPPER_FUT_YAHOO        5    quintile   2561        1.632030              1.609428             -0.022603     0.808730           0.799996        0.197970              0.178836
hist_gradient_boosting COPPER_FUT_YAHOO       20      binary   2450        0.698741              0.692860             -0.005881     0.252855           0.249852        0.499592              0.544082
hist_gradient_boosting COPPER_FUT_YAHOO       20    quintile   2450        1.663461              1.609494             -0.053967     0.820526           0.800023        0.190612              0.176327
hist_gradient_boosting     ETHUSDT_SPOT        5      binary   3041        0.740391              0.694265             -0.046126     0.270577           0.250557        0.497205              0.509701
hist_gradient_boosting     ETHUSDT_SPOT        5    quintile   3041        1.710709              1.609611             -0.101098     0.839225           0.800069        0.230845              0.158829
hist_gradient_boosting     ETHUSDT_SPOT       20      binary   2995        0.867453              0.702778             -0.164676     0.312420           0.254773        0.483806              0.449416
hist_gradient_boosting     ETHUSDT_SPOT       20    quintile   2995        1.986902              1.609714             -0.377188     0.925356           0.800111        0.193656              0.127880
hist_gradient_boosting   GOLD_FUT_YAHOO        5      binary   3207        0.734176              0.691413             -0.042764     0.268196           0.249133        0.493920              0.530090
hist_gradient_boosting   GOLD_FUT_YAHOO        5    quintile   3207        1.713737              1.609476             -0.104262     0.840657           0.800015        0.220143              0.194886
hist_gradient_boosting   GOLD_FUT_YAHOO       20      binary   3114        0.801415              0.699555             -0.101859     0.292282           0.253151        0.487155              0.498394
hist_gradient_boosting   GOLD_FUT_YAHOO       20    quintile   3114        1.858813              1.609345             -0.249468     0.889417           0.799963        0.191715              0.175658
hist_gradient_boosting            IMOEX        5      binary   2254        0.692086              0.688157             -0.003929     0.249266           0.247507        0.543922              0.557232
hist_gradient_boosting            IMOEX        5    quintile   2254        1.596236              1.609543              0.013307     0.794270           0.800042        0.269299              0.141083
hist_gradient_boosting            IMOEX       20      binary   2104        0.680287              0.669430             -0.010857     0.242823           0.238223        0.602186              0.616920
hist_gradient_boosting            IMOEX       20    quintile   2104        1.567182              1.609535              0.042353     0.784290           0.800039        0.282795              0.108365
hist_gradient_boosting  NASDAQ100_INDEX        5      binary   9018        0.711963              0.682594             -0.029368     0.257768           0.244739        0.537591              0.574961
hist_gradient_boosting  NASDAQ100_INDEX        5    quintile   9018        1.615972              1.609460             -0.006512     0.805517           0.800009        0.258927              0.183855
hist_gradient_boosting  NASDAQ100_INDEX       20      binary   9003        0.730139              0.664698             -0.065440     0.261438           0.235874        0.579140              0.624792
hist_gradient_boosting  NASDAQ100_INDEX       20    quintile   9003        1.753031              1.609454             -0.143578     0.855422           0.800006        0.226924              0.192380
hist_gradient_boosting             RGBI        5      binary   4907        0.703031              0.695982             -0.007049     0.254285           0.251397        0.531689              0.514571
hist_gradient_boosting             RGBI        5    quintile   4907        1.580742              1.609515              0.028773     0.788204           0.800031        0.273894              0.237620
hist_gradient_boosting             RGBI       20      binary   4473        0.722298              0.701391             -0.020907     0.262202           0.253941        0.538788              0.525822
hist_gradient_boosting             RGBI       20    quintile   4473        1.675975              1.609482             -0.066493     0.824380           0.800018        0.261346              0.262464
hist_gradient_boosting      SP500_INDEX        5      binary   8210        0.701505              0.682833             -0.018672     0.253273           0.244859        0.544945              0.574056
hist_gradient_boosting      SP500_INDEX        5    quintile   8210        1.604812              1.609446              0.004634     0.801194           0.800003        0.263216              0.203410
hist_gradient_boosting      SP500_INDEX       20      binary   8212        0.727855              0.661137             -0.066718     0.258682           0.234142        0.584754              0.629566
hist_gradient_boosting      SP500_INDEX       20    quintile   8212        1.734452              1.609456             -0.124996     0.843682           0.800007        0.245860              0.215416

## Period robustness

                 model    instrument_id  horizon target_type    period    n  model_log_loss  climatology_log_loss  improvement  relative_degradation
         decision_tree  BRENT_FUT_YAHOO        5      binary 2020_2021  505        0.703325              0.687361    -0.015964              0.023225
         decision_tree  BRENT_FUT_YAHOO        5      binary 2022_2023  395        0.691766              0.690413    -0.001352              0.001959
         decision_tree  BRENT_FUT_YAHOO        5      binary 2024_plus  500        0.711805              0.693532    -0.018273              0.026348
         decision_tree  BRENT_FUT_YAHOO        5      binary  pre_2020 1107        0.693152              0.691897    -0.001255              0.001814
         decision_tree  BRENT_FUT_YAHOO        5    quintile 2020_2021  505        1.574722              1.609316     0.034594             -0.021496
         decision_tree  BRENT_FUT_YAHOO        5    quintile 2022_2023  395        1.629718              1.609300    -0.020418              0.012687
         decision_tree  BRENT_FUT_YAHOO        5    quintile 2024_plus  500        1.642568              1.609385    -0.033183              0.020619
         decision_tree  BRENT_FUT_YAHOO        5    quintile  pre_2020 1107        1.615094              1.609506    -0.005588              0.003472
         decision_tree  BRENT_FUT_YAHOO       20      binary 2020_2021  505        0.663369              0.667889     0.004520             -0.006767
         decision_tree  BRENT_FUT_YAHOO       20      binary 2022_2023  503        0.741120              0.709409    -0.031711              0.044700
         decision_tree  BRENT_FUT_YAHOO       20      binary 2024_plus  293        0.729882              0.694809    -0.035072              0.050478
         decision_tree  BRENT_FUT_YAHOO       20      binary  pre_2020 1171        0.723732              0.702334    -0.021398              0.030467
         decision_tree  BRENT_FUT_YAHOO       20    quintile 2020_2021  505        1.733209              1.609200    -0.124009              0.077063
         decision_tree  BRENT_FUT_YAHOO       20    quintile 2022_2023  503        1.742169              1.609386    -0.132783              0.082505
         decision_tree  BRENT_FUT_YAHOO       20    quintile 2024_plus  293        1.630790              1.609588    -0.021202              0.013173
         decision_tree  BRENT_FUT_YAHOO       20    quintile  pre_2020 1171        1.660146              1.609338    -0.050808              0.031571
         decision_tree     BTCUSDT_SPOT        5      binary 2020_2021  731        0.735343              0.679940    -0.055403              0.081483
         decision_tree     BTCUSDT_SPOT        5      binary 2022_2023  730        0.719968              0.700062    -0.019906              0.028435
         decision_tree     BTCUSDT_SPOT        5      binary 2024_plus 1062        0.714671              0.696605    -0.018065              0.025933
         decision_tree     BTCUSDT_SPOT        5      binary  pre_2020 1675        0.758322              0.691602    -0.066720              0.096472
         decision_tree     BTCUSDT_SPOT        5    quintile 2020_2021  731        1.700995              1.609335    -0.091660              0.056955
         decision_tree     BTCUSDT_SPOT        5    quintile 2022_2023  730        1.600138              1.609552     0.009414             -0.005849
         decision_tree     BTCUSDT_SPOT        5    quintile 2024_plus 1062        1.804729              1.609509    -0.195219              0.121291
         decision_tree     BTCUSDT_SPOT        5    quintile  pre_2020 1675        1.881263              1.609450    -0.271813              0.168885
         decision_tree     BTCUSDT_SPOT       20      binary 2020_2021  731        1.532354              0.679519    -0.852835              1.255056
         decision_tree     BTCUSDT_SPOT       20      binary 2022_2023  730        1.328559              0.699480    -0.629078              0.899351
         decision_tree     BTCUSDT_SPOT       20      binary 2024_plus 1047        0.998825              0.702529    -0.296296              0.421756
         decision_tree     BTCUSDT_SPOT       20      binary  pre_2020 1645        1.814320              0.693312    -1.121008              1.616888
         decision_tree     BTCUSDT_SPOT       20    quintile 2020_2021  731        2.959964              1.609226    -1.350737              0.839371
         decision_tree     BTCUSDT_SPOT       20    quintile 2022_2023  730        1.775169              1.609597    -0.165571              0.102865
         decision_tree     BTCUSDT_SPOT       20    quintile 2024_plus 1047        2.182705              1.609511    -0.573193              0.356129
         decision_tree     BTCUSDT_SPOT       20    quintile  pre_2020 1645        3.142125              1.609132    -1.532993              0.952683
         decision_tree       CNYRUB_TOM        5      binary 2024_plus  514        0.689572              0.692644     0.003073             -0.004436
         decision_tree       CNYRUB_TOM        5      binary  pre_2020  559        0.756846              0.701990    -0.054856              0.078144
         decision_tree       CNYRUB_TOM        5    quintile 2024_plus  514        1.613399              1.609451    -0.003947              0.002453
         decision_tree       CNYRUB_TOM        5    quintile  pre_2020  559        1.699209              1.609649    -0.089560              0.055639
         decision_tree       CNYRUB_TOM       20      binary 2024_plus  482        0.782948              0.703615    -0.079332              0.112749
         decision_tree       CNYRUB_TOM       20      binary  pre_2020  543        0.807886              0.756639    -0.051247              0.067730
         decision_tree       CNYRUB_TOM       20    quintile 2024_plus  482        3.035576              1.609465    -1.426110              0.886077
         decision_tree       CNYRUB_TOM       20    quintile  pre_2020  543        1.761284              1.610118    -0.151166              0.093885
         decision_tree COPPER_FUT_YAHOO        5      binary 2020_2021  505        0.708666              0.693907    -0.014759              0.021270
         decision_tree COPPER_FUT_YAHOO        5      binary 2022_2023  503        0.704328              0.693485    -0.010842              0.015634
         decision_tree COPPER_FUT_YAHOO        5      binary 2024_plus  628        0.702335              0.691378    -0.010957              0.015848
         decision_tree COPPER_FUT_YAHOO        5      binary  pre_2020  925        0.702778              0.693378    -0.009399              0.013556
         decision_tree COPPER_FUT_YAHOO        5    quintile 2020_2021  505        1.619971              1.609444    -0.010527              0.006541
         decision_tree COPPER_FUT_YAHOO        5    quintile 2022_2023  503        1.611605              1.609408    -0.002197              0.001365
         decision_tree COPPER_FUT_YAHOO        5    quintile 2024_plus  628        1.627344              1.609397    -0.017947              0.011151
         decision_tree COPPER_FUT_YAHOO        5    quintile  pre_2020  925        1.618443              1.609450    -0.008993              0.005588
         decision_tree COPPER_FUT_YAHOO       20      binary 2020_2021   64        0.655573              0.692601     0.037028             -0.053462
         decision_tree COPPER_FUT_YAHOO       20      binary 2022_2023  503        0.697639              0.695030    -0.002609              0.003753
         decision_tree COPPER_FUT_YAHOO       20      binary 2024_plus  633        0.674243              0.687123     0.012881             -0.018746
         decision_tree COPPER_FUT_YAHOO       20      binary  pre_2020 1250        0.708153              0.694905    -0.013249              0.019065
         decision_tree COPPER_FUT_YAHOO       20    quintile 2020_2021   64        1.590186              1.609561     0.019375             -0.012037
         decision_tree COPPER_FUT_YAHOO       20    quintile 2022_2023  503        1.858208              1.609453    -0.248755              0.154559
         decision_tree COPPER_FUT_YAHOO       20    quintile 2024_plus  633        1.770247              1.609389    -0.160858              0.099950
         decision_tree COPPER_FUT_YAHOO       20    quintile  pre_2020 1250        1.623474              1.609561    -0.013913              0.008644
         decision_tree     ETHUSDT_SPOT        5      binary 2020_2021  731        0.743674              0.688979    -0.054695              0.079385
         decision_tree     ETHUSDT_SPOT        5      binary 2022_2023  730        0.737794              0.695800    -0.041994              0.060354
         decision_tree     ETHUSDT_SPOT        5      binary 2024_plus 1062        0.718424              0.696119    -0.022305              0.032042
         decision_tree     ETHUSDT_SPOT        5      binary  pre_2020  518        0.783368              0.695760    -0.087608              0.125917
         decision_tree     ETHUSDT_SPOT        5    quintile 2020_2021  731        1.750243              1.609377    -0.140866              0.087528
         decision_tree     ETHUSDT_SPOT        5    quintile 2022_2023  730        2.293015              1.609687    -0.683328              0.424510
         decision_tree     ETHUSDT_SPOT        5    quintile 2024_plus 1062        1.804809              1.609503    -0.195307              0.121346
         decision_tree     ETHUSDT_SPOT        5    quintile  pre_2020  518        2.169946              1.610056    -0.559890              0.347746
         decision_tree     ETHUSDT_SPOT       20      binary 2020_2021  731        1.055005              0.705054    -0.349951              0.496346
         decision_tree     ETHUSDT_SPOT       20      binary 2022_2023  730        0.801140              0.703983    -0.097157              0.138010
         decision_tree     ETHUSDT_SPOT       20      binary 2024_plus 1047        0.693281              0.698708     0.005427             -0.007767
         decision_tree     ETHUSDT_SPOT       20      binary  pre_2020  487        2.224004              0.706303    -1.517701              2.148795
         decision_tree     ETHUSDT_SPOT       20    quintile 2020_2021  731        3.457442              1.609613    -1.847830              1.147996
         decision_tree     ETHUSDT_SPOT       20    quintile 2022_2023  730        2.015731              1.609748    -0.405982              0.252202
         decision_tree     ETHUSDT_SPOT       20    quintile 2024_plus 1047        2.340591              1.609562    -0.731029              0.454179
         decision_tree     ETHUSDT_SPOT       20    quintile  pre_2020  487        3.086858              1.610141    -1.476717              0.917135
         decision_tree   GOLD_FUT_YAHOO        5      binary 2020_2021  505        0.730667              0.687621    -0.043046              0.062601
         decision_tree   GOLD_FUT_YAHOO        5      binary 2022_2023  501        0.705852              0.693593    -0.012258              0.017674
         decision_tree   GOLD_FUT_YAHOO        5      binary 2024_plus  644        0.730762              0.684924    -0.045838              0.066925
         decision_tree   GOLD_FUT_YAHOO        5      binary  pre_2020 1557        0.786837              0.694625    -0.092212              0.132751
         decision_tree   GOLD_FUT_YAHOO        5    quintile 2020_2021  505        1.661979              1.609451    -0.052527              0.032637
         decision_tree   GOLD_FUT_YAHOO        5    quintile 2022_2023  501        1.667094              1.609384    -0.057711              0.035859
         decision_tree   GOLD_FUT_YAHOO        5    quintile 2024_plus  644        1.641361              1.609382    -0.031979              0.019870
         decision_tree   GOLD_FUT_YAHOO        5    quintile  pre_2020 1557        1.717522              1.609552    -0.107970              0.067081
         decision_tree   GOLD_FUT_YAHOO       20      binary 2020_2021  505        0.747381              0.702422    -0.044960              0.064007
         decision_tree   GOLD_FUT_YAHOO       20      binary 2022_2023  501        0.730411              0.696574    -0.033837              0.048576
         decision_tree   GOLD_FUT_YAHOO       20      binary 2024_plus  614        0.783940              0.696292    -0.087649              0.125880
         decision_tree   GOLD_FUT_YAHOO       20      binary  pre_2020 1494        0.850472              0.700927    -0.149544              0.213352
         decision_tree   GOLD_FUT_YAHOO       20    quintile 2020_2021  505        2.598088              1.609437    -0.988651              0.614283
         decision_tree   GOLD_FUT_YAHOO       20    quintile 2022_2023  501        1.681721              1.609437    -0.072284              0.044913
         decision_tree   GOLD_FUT_YAHOO       20    quintile 2024_plus  614        2.862944              1.609348    -1.253596              0.778947
         decision_tree   GOLD_FUT_YAHOO       20    quintile  pre_2020 1494        2.256231              1.609282    -0.646948              0.402011
         decision_tree            IMOEX        5      binary 2020_2021  455        0.691379              0.685745    -0.005633              0.008215
         decision_tree            IMOEX        5      binary 2022_2023  441        0.677688              0.672147    -0.005541              0.008244
         decision_tree            IMOEX        5      binary 2024_plus  614        0.708994              0.707863    -0.001131              0.001598
         decision_tree            IMOEX        5      binary  pre_2020  744        0.686070              0.682860    -0.003210              0.004701
         decision_tree            IMOEX        5    quintile 2020_2021  455        1.582347              1.609505     0.027157             -0.016873
         decision_tree            IMOEX        5    quintile 2022_2023  441        1.560644              1.609466     0.048822             -0.030334
         decision_tree            IMOEX        5    quintile 2024_plus  614        1.589958              1.609481     0.019522             -0.012130
         decision_tree            IMOEX        5    quintile  pre_2020  744        1.617161              1.609664    -0.007496              0.004657
         decision_tree            IMOEX       20      binary 2020_2021  455        0.677219              0.662015    -0.015204              0.022966
         decision_tree            IMOEX       20      binary 2022_2023  441        0.671257              0.675503     0.004246             -0.006285
         decision_tree            IMOEX       20      binary 2024_plus   89        0.621143              0.623800     0.002657             -0.004260
         decision_tree            IMOEX       20      binary  pre_2020 1119        0.685277              0.673681    -0.011596              0.017212
         decision_tree            IMOEX       20    quintile 2020_2021  455        1.562273              1.609512     0.047239             -0.029350
         decision_tree            IMOEX       20    quintile 2022_2023  441        1.603453              1.609491     0.006038             -0.003752
         decision_tree            IMOEX       20    quintile 2024_plus   89        1.505217              1.609419     0.104202             -0.064745
         decision_tree            IMOEX       20    quintile  pre_2020 1119        1.569995              1.609571     0.039575             -0.024587
         decision_tree  NASDAQ100_INDEX        5      binary 2020_2021  505        0.670224              0.668731    -0.001493              0.002233
         decision_tree  NASDAQ100_INDEX        5      binary 2022_2023  502        0.721249              0.691444    -0.029806              0.043106
         decision_tree  NASDAQ100_INDEX        5      binary 2024_plus  727        0.703097              0.680843    -0.022254              0.032686
         decision_tree  NASDAQ100_INDEX        5      binary  pre_2020 7284        0.714947              0.683120    -0.031827              0.046591
         decision_tree  NASDAQ100_INDEX        5    quintile 2020_2021  505        1.575273              1.609411     0.034139             -0.021212
         decision_tree  NASDAQ100_INDEX        5    quintile 2022_2023  502        1.614568              1.609412    -0.005155              0.003203
         decision_tree  NASDAQ100_INDEX        5    quintile 2024_plus  727        1.628753              1.609471    -0.019282              0.011981
         decision_tree  NASDAQ100_INDEX        5    quintile  pre_2020 7284        1.636670              1.609466    -0.027204              0.016903
         decision_tree  NASDAQ100_INDEX       20      binary 2020_2021  505        1.468197              0.627585    -0.840612              1.339440
         decision_tree  NASDAQ100_INDEX       20      binary 2022_2023  502        0.721540              0.689297    -0.032243              0.046776
         decision_tree  NASDAQ100_INDEX       20      binary 2024_plus  712        1.159160              0.650640    -0.508520              0.781569
         decision_tree  NASDAQ100_INDEX       20      binary  pre_2020 7284        0.760347              0.666950    -0.093397              0.140036
         decision_tree  NASDAQ100_INDEX       20    quintile 2020_2021  505        1.566535              1.609381     0.042846             -0.026622
         decision_tree  NASDAQ100_INDEX       20    quintile 2022_2023  502        1.561781              1.609417     0.047636             -0.029598
         decision_tree  NASDAQ100_INDEX       20    quintile 2024_plus  712        1.648787              1.609465    -0.039322              0.024432
         decision_tree  NASDAQ100_INDEX       20    quintile  pre_2020 7284        2.014724              1.609460    -0.405264              0.251801
         decision_tree             RGBI        5      binary 2020_2021  505        0.708688              0.703754    -0.004934              0.007011
         decision_tree             RGBI        5      binary 2022_2023  491        0.688764              0.701411     0.012647             -0.018031
         decision_tree             RGBI        5      binary 2024_plus  583        0.691579              0.699896     0.008317             -0.011884
         decision_tree             RGBI        5      binary  pre_2020 3328        0.708094              0.693315    -0.014779              0.021316
         decision_tree             RGBI        5    quintile 2020_2021  505        1.651619              1.609337    -0.042282              0.026273
         decision_tree             RGBI        5    quintile 2022_2023  491        1.486947              1.609373     0.122426             -0.076070
         decision_tree             RGBI        5    quintile 2024_plus  583        1.529082              1.609238     0.080156             -0.049810
         decision_tree             RGBI        5    quintile  pre_2020 3328        1.620325              1.609612    -0.010713              0.006656
         decision_tree             RGBI       20      binary 2020_2021  505        0.773130              0.752691    -0.020439              0.027155
         decision_tree             RGBI       20      binary 2022_2023  491        0.682016              0.709023     0.027007             -0.038091
         decision_tree             RGBI       20      binary 2024_plus  568        0.782708              0.703298    -0.079410              0.112910
         decision_tree             RGBI       20      binary  pre_2020 2909        0.715067              0.690825    -0.024242              0.035091
         decision_tree             RGBI       20    quintile 2020_2021  505        1.630822              1.609354    -0.021468              0.013339
         decision_tree             RGBI       20    quintile 2022_2023  491        4.316941              1.609367    -2.707574              1.682384
         decision_tree             RGBI       20    quintile 2024_plus  568        2.922062              1.609231    -1.312831              0.815812
         decision_tree             RGBI       20    quintile  pre_2020 2909        1.673045              1.609573    -0.063472              0.039434
         decision_tree      SP500_INDEX        5      binary 2020_2021  487        0.662611              0.662824     0.000213             -0.000322
         decision_tree      SP500_INDEX        5      binary 2022_2023  483        0.723617              0.695820    -0.027798              0.039950
         decision_tree      SP500_INDEX        5      binary 2024_plus  698        0.702657              0.676538    -0.026119              0.038607
         decision_tree      SP500_INDEX        5      binary  pre_2020 6542        0.705729              0.684036    -0.021694              0.031714
         decision_tree      SP500_INDEX        5    quintile 2020_2021  487        1.558346              1.609385     0.051040             -0.031714
         decision_tree      SP500_INDEX        5    quintile 2022_2023  483        1.592700              1.609397     0.016697             -0.010375
         decision_tree      SP500_INDEX        5    quintile 2024_plus  698        1.559923              1.609451     0.049529             -0.030774
         decision_tree      SP500_INDEX        5    quintile  pre_2020 6542        1.592264              1.609453     0.017190             -0.010681
         decision_tree      SP500_INDEX       20      binary 2020_2021  487        0.701745              0.594005    -0.107740              0.181378
         decision_tree      SP500_INDEX       20      binary 2022_2023  483        0.780445              0.711057    -0.069388              0.097584
         decision_tree      SP500_INDEX       20      binary 2024_plus  683        0.940643              0.626732    -0.313911              0.500869
         decision_tree      SP500_INDEX       20      binary  pre_2020 6559        0.961961              0.666028    -0.295933              0.444325
         decision_tree      SP500_INDEX       20    quintile 2020_2021  487        1.529527              1.609413     0.079886             -0.049637
         decision_tree      SP500_INDEX       20    quintile 2022_2023  483        1.558538              1.609383     0.050845             -0.031593
         decision_tree      SP500_INDEX       20    quintile 2024_plus  683        1.545100              1.609455     0.064354             -0.039985
         decision_tree      SP500_INDEX       20    quintile  pre_2020 6559        1.874678              1.609464    -0.265214              0.164784
hist_gradient_boosting  BRENT_FUT_YAHOO        5      binary 2020_2021  505        0.694519              0.687361    -0.007158              0.010414
hist_gradient_boosting  BRENT_FUT_YAHOO        5      binary 2022_2023  395        0.681632              0.690413     0.008781             -0.012719
hist_gradient_boosting  BRENT_FUT_YAHOO        5      binary 2024_plus  500        0.706230              0.693532    -0.012698              0.018309
hist_gradient_boosting  BRENT_FUT_YAHOO        5      binary  pre_2020 1107        0.697425              0.691897    -0.005528              0.007990
hist_gradient_boosting  BRENT_FUT_YAHOO        5    quintile 2020_2021  505        1.579403              1.609316     0.029913             -0.018587
hist_gradient_boosting  BRENT_FUT_YAHOO        5    quintile 2022_2023  395        1.610915              1.609300    -0.001614              0.001003
hist_gradient_boosting  BRENT_FUT_YAHOO        5    quintile 2024_plus  500        1.636975              1.609385    -0.027590              0.017143
hist_gradient_boosting  BRENT_FUT_YAHOO        5    quintile  pre_2020 1107        1.628833              1.609506    -0.019327              0.012008
hist_gradient_boosting  BRENT_FUT_YAHOO       20      binary 2020_2021  505        0.666487              0.667889     0.001401             -0.002098
hist_gradient_boosting  BRENT_FUT_YAHOO       20      binary 2022_2023  503        0.738446              0.709409    -0.029036              0.040930
hist_gradient_boosting  BRENT_FUT_YAHOO       20      binary 2024_plus  293        0.729071              0.694809    -0.034262              0.049311
hist_gradient_boosting  BRENT_FUT_YAHOO       20      binary  pre_2020 1171        0.717786              0.702334    -0.015452              0.022001
hist_gradient_boosting  BRENT_FUT_YAHOO       20    quintile 2020_2021  505        1.703415              1.609200    -0.094215              0.058548
hist_gradient_boosting  BRENT_FUT_YAHOO       20    quintile 2022_2023  503        1.768335              1.609386    -0.158949              0.098763
hist_gradient_boosting  BRENT_FUT_YAHOO       20    quintile 2024_plus  293        1.664574              1.609588    -0.054986              0.034161
hist_gradient_boosting  BRENT_FUT_YAHOO       20    quintile  pre_2020 1171        1.667218              1.609338    -0.057880              0.035965
hist_gradient_boosting     BTCUSDT_SPOT        5      binary 2020_2021  731        0.681273              0.679940    -0.001333              0.001960
hist_gradient_boosting     BTCUSDT_SPOT        5      binary 2022_2023  730        0.714611              0.700062    -0.014549              0.020782
hist_gradient_boosting     BTCUSDT_SPOT        5      binary 2024_plus 1062        0.712920              0.696605    -0.016314              0.023420
hist_gradient_boosting     BTCUSDT_SPOT        5      binary  pre_2020 1675        0.744200              0.691602    -0.052599              0.076054
hist_gradient_boosting     BTCUSDT_SPOT        5    quintile 2020_2021  731        1.719652              1.609335    -0.110316              0.068548
hist_gradient_boosting     BTCUSDT_SPOT        5    quintile 2022_2023  730        1.628782              1.609552    -0.019230              0.011947
hist_gradient_boosting     BTCUSDT_SPOT        5    quintile 2024_plus 1062        1.637686              1.609509    -0.028177              0.017507
hist_gradient_boosting     BTCUSDT_SPOT        5    quintile  pre_2020 1675        1.748867              1.609450    -0.139416              0.086624
hist_gradient_boosting     BTCUSDT_SPOT       20      binary 2020_2021  731        0.792853              0.679519    -0.113333              0.166785
hist_gradient_boosting     BTCUSDT_SPOT       20      binary 2022_2023  730        0.711584              0.699480    -0.012103              0.017303
hist_gradient_boosting     BTCUSDT_SPOT       20      binary 2024_plus 1047        0.767962              0.702529    -0.065433              0.093139
hist_gradient_boosting     BTCUSDT_SPOT       20      binary  pre_2020 1645        0.861291              0.693312    -0.167979              0.242284
hist_gradient_boosting     BTCUSDT_SPOT       20    quintile 2020_2021  731        1.875634              1.609226    -0.266407              0.165550
hist_gradient_boosting     BTCUSDT_SPOT       20    quintile 2022_2023  730        1.726239              1.609597    -0.116641              0.072466
hist_gradient_boosting     BTCUSDT_SPOT       20    quintile 2024_plus 1047        1.627422              1.609511    -0.017911              0.011128
hist_gradient_boosting     BTCUSDT_SPOT       20    quintile  pre_2020 1645        2.035881              1.609132    -0.426749              0.265204
hist_gradient_boosting       CNYRUB_TOM        5      binary 2024_plus  514        0.691987              0.692644     0.000658             -0.000949
hist_gradient_boosting       CNYRUB_TOM        5      binary  pre_2020  559        0.763140              0.701990    -0.061150              0.087110
hist_gradient_boosting       CNYRUB_TOM        5    quintile 2024_plus  514        1.634048              1.609451    -0.024597              0.015283
hist_gradient_boosting       CNYRUB_TOM        5    quintile  pre_2020  559        1.691822              1.609649    -0.082173              0.051050
hist_gradient_boosting       CNYRUB_TOM       20      binary 2024_plus  482        0.762863              0.703615    -0.059247              0.084204
hist_gradient_boosting       CNYRUB_TOM       20      binary  pre_2020  543        0.897250              0.756639    -0.140611              0.185836
hist_gradient_boosting       CNYRUB_TOM       20    quintile 2024_plus  482        1.746289              1.609465    -0.136824              0.085012
hist_gradient_boosting       CNYRUB_TOM       20    quintile  pre_2020  543        1.800301              1.610118    -0.190182              0.118117
hist_gradient_boosting COPPER_FUT_YAHOO        5      binary 2020_2021  505        0.704122              0.693907    -0.010215              0.014720
hist_gradient_boosting COPPER_FUT_YAHOO        5      binary 2022_2023  503        0.697821              0.693485    -0.004335              0.006251
hist_gradient_boosting COPPER_FUT_YAHOO        5      binary 2024_plus  628        0.699422              0.691378    -0.008045              0.011636
hist_gradient_boosting COPPER_FUT_YAHOO        5      binary  pre_2020  925        0.704255              0.693378    -0.010876              0.015686
hist_gradient_boosting COPPER_FUT_YAHOO        5    quintile 2020_2021  505        1.645242              1.609444    -0.035798              0.022242
hist_gradient_boosting COPPER_FUT_YAHOO        5    quintile 2022_2023  503        1.623202              1.609408    -0.013794              0.008571
hist_gradient_boosting COPPER_FUT_YAHOO        5    quintile 2024_plus  628        1.633512              1.609397    -0.024115              0.014984
hist_gradient_boosting COPPER_FUT_YAHOO        5    quintile  pre_2020  925        1.628612              1.609450    -0.019162              0.011906
hist_gradient_boosting COPPER_FUT_YAHOO       20      binary 2020_2021   64        0.674022              0.692601     0.018579             -0.026824
hist_gradient_boosting COPPER_FUT_YAHOO       20      binary 2022_2023  503        0.699541              0.695030    -0.004511              0.006490
hist_gradient_boosting COPPER_FUT_YAHOO       20      binary 2024_plus  633        0.679453              0.687123     0.007671             -0.011164
hist_gradient_boosting COPPER_FUT_YAHOO       20      binary  pre_2020 1250        0.709452              0.694905    -0.014547              0.020934
hist_gradient_boosting COPPER_FUT_YAHOO       20    quintile 2020_2021   64        1.644564              1.609561    -0.035004              0.021747
hist_gradient_boosting COPPER_FUT_YAHOO       20    quintile 2022_2023  503        1.687982              1.609453    -0.078529              0.048792
hist_gradient_boosting COPPER_FUT_YAHOO       20    quintile 2024_plus  633        1.653780              1.609389    -0.044390              0.027582
hist_gradient_boosting COPPER_FUT_YAHOO       20    quintile  pre_2020 1250        1.659464              1.609561    -0.049903              0.031004
hist_gradient_boosting     ETHUSDT_SPOT        5      binary 2020_2021  731        0.755599              0.688979    -0.066620              0.096694
hist_gradient_boosting     ETHUSDT_SPOT        5      binary 2022_2023  730        0.725251              0.695800    -0.029452              0.042328
hist_gradient_boosting     ETHUSDT_SPOT        5      binary 2024_plus 1062        0.709960              0.696119    -0.013841              0.019883
hist_gradient_boosting     ETHUSDT_SPOT        5      binary  pre_2020  518        0.802657              0.695760    -0.106897              0.153640
hist_gradient_boosting     ETHUSDT_SPOT        5    quintile 2020_2021  731        1.727245              1.609377    -0.117868              0.073238
hist_gradient_boosting     ETHUSDT_SPOT        5    quintile 2022_2023  730        1.632251              1.609687    -0.022564              0.014018
hist_gradient_boosting     ETHUSDT_SPOT        5    quintile 2024_plus 1062        1.667715              1.609503    -0.058213              0.036168
hist_gradient_boosting     ETHUSDT_SPOT        5    quintile  pre_2020  518        1.886086              1.610056    -0.276030              0.171441
hist_gradient_boosting     ETHUSDT_SPOT       20      binary 2020_2021  731        0.918926              0.705054    -0.213871              0.303340
hist_gradient_boosting     ETHUSDT_SPOT       20      binary 2022_2023  730        0.824554              0.703983    -0.120571              0.171269
hist_gradient_boosting     ETHUSDT_SPOT       20      binary 2024_plus 1047        0.769293              0.698708    -0.070585              0.101022
hist_gradient_boosting     ETHUSDT_SPOT       20      binary  pre_2020  487        1.065532              0.706303    -0.359229              0.508605
hist_gradient_boosting     ETHUSDT_SPOT       20    quintile 2020_2021  731        2.055533              1.609613    -0.445920              0.277036
hist_gradient_boosting     ETHUSDT_SPOT       20    quintile 2022_2023  730        1.822699              1.609748    -0.212950              0.132288
hist_gradient_boosting     ETHUSDT_SPOT       20    quintile 2024_plus 1047        1.947315              1.609562    -0.337753              0.209842
hist_gradient_boosting     ETHUSDT_SPOT       20    quintile  pre_2020  487        2.215131              1.610141    -0.604990              0.375737
hist_gradient_boosting   GOLD_FUT_YAHOO        5      binary 2020_2021  505        0.709775              0.687621    -0.022153              0.032217
hist_gradient_boosting   GOLD_FUT_YAHOO        5      binary 2022_2023  501        0.710828              0.693593    -0.017235              0.024848
hist_gradient_boosting   GOLD_FUT_YAHOO        5      binary 2024_plus  644        0.728650              0.684924    -0.043726              0.063841
hist_gradient_boosting   GOLD_FUT_YAHOO        5      binary  pre_2020 1557        0.751890              0.694625    -0.057265              0.082440
hist_gradient_boosting   GOLD_FUT_YAHOO        5    quintile 2020_2021  505        1.688352              1.609451    -0.078900              0.049023
hist_gradient_boosting   GOLD_FUT_YAHOO        5    quintile 2022_2023  501        1.712611              1.609384    -0.103227              0.064141
hist_gradient_boosting   GOLD_FUT_YAHOO        5    quintile 2024_plus  644        1.645391              1.609382    -0.036009              0.022375
hist_gradient_boosting   GOLD_FUT_YAHOO        5    quintile  pre_2020 1557        1.750603              1.609552    -0.141050              0.087633
hist_gradient_boosting   GOLD_FUT_YAHOO       20      binary 2020_2021  505        0.762885              0.702422    -0.060463              0.086078
hist_gradient_boosting   GOLD_FUT_YAHOO       20      binary 2022_2023  501        0.763005              0.696574    -0.066431              0.095369
hist_gradient_boosting   GOLD_FUT_YAHOO       20      binary 2024_plus  614        0.810662              0.696292    -0.114371              0.164257
hist_gradient_boosting   GOLD_FUT_YAHOO       20      binary  pre_2020 1494        0.823518              0.700927    -0.122591              0.174898
hist_gradient_boosting   GOLD_FUT_YAHOO       20    quintile 2020_2021  505        1.790516              1.609437    -0.181079              0.112511
hist_gradient_boosting   GOLD_FUT_YAHOO       20    quintile 2022_2023  501        1.737398              1.609437    -0.127961              0.079507
hist_gradient_boosting   GOLD_FUT_YAHOO       20    quintile 2024_plus  614        1.892893              1.609348    -0.283546              0.176187
hist_gradient_boosting   GOLD_FUT_YAHOO       20    quintile  pre_2020 1494        1.908607              1.609282    -0.299325              0.185999
hist_gradient_boosting            IMOEX        5      binary 2020_2021  455        0.698480              0.685745    -0.012734              0.018570
hist_gradient_boosting            IMOEX        5      binary 2022_2023  441        0.669276              0.672147     0.002871             -0.004271
hist_gradient_boosting            IMOEX        5      binary 2024_plus  614        0.714090              0.707863    -0.006226              0.008796
hist_gradient_boosting            IMOEX        5      binary  pre_2020  744        0.683538              0.682860    -0.000678              0.000993
hist_gradient_boosting            IMOEX        5    quintile 2020_2021  455        1.544253              1.609505     0.065251             -0.040541
hist_gradient_boosting            IMOEX        5    quintile 2022_2023  441        1.561334              1.609466     0.048132             -0.029906
hist_gradient_boosting            IMOEX        5    quintile 2024_plus  614        1.592649              1.609481     0.016831             -0.010458
hist_gradient_boosting            IMOEX        5    quintile  pre_2020  744        1.651674              1.609664    -0.042010              0.026098
hist_gradient_boosting            IMOEX       20      binary 2020_2021  455        0.675620              0.662015    -0.013605              0.020551
hist_gradient_boosting            IMOEX       20      binary 2022_2023  441        0.680416              0.675503    -0.004913              0.007273
hist_gradient_boosting            IMOEX       20      binary 2024_plus   89        0.586973              0.623800     0.036827             -0.059037
hist_gradient_boosting            IMOEX       20      binary  pre_2020 1119        0.689556              0.673681    -0.015875              0.023564
hist_gradient_boosting            IMOEX       20    quintile 2020_2021  455        1.563639              1.609512     0.045872             -0.028501
hist_gradient_boosting            IMOEX       20    quintile 2022_2023  441        1.626998              1.609491    -0.017507              0.010877
hist_gradient_boosting            IMOEX       20    quintile 2024_plus   89        1.382022              1.609419     0.227397             -0.141291
hist_gradient_boosting            IMOEX       20    quintile  pre_2020 1119        1.559775              1.609571     0.049796             -0.030937
hist_gradient_boosting  NASDAQ100_INDEX        5      binary 2020_2021  505        0.679957              0.668731    -0.011227              0.016788
hist_gradient_boosting  NASDAQ100_INDEX        5      binary 2022_2023  502        0.712268              0.691444    -0.020824              0.030116
hist_gradient_boosting  NASDAQ100_INDEX        5      binary 2024_plus  727        0.695852              0.680843    -0.015009              0.022045
hist_gradient_boosting  NASDAQ100_INDEX        5      binary  pre_2020 7284        0.715768              0.683120    -0.032648              0.047793
hist_gradient_boosting  NASDAQ100_INDEX        5    quintile 2020_2021  505        1.625513              1.609411    -0.016102              0.010005
hist_gradient_boosting  NASDAQ100_INDEX        5    quintile 2022_2023  502        1.639077              1.609412    -0.029665              0.018432
hist_gradient_boosting  NASDAQ100_INDEX        5    quintile 2024_plus  727        1.612255              1.609471    -0.002784              0.001730
hist_gradient_boosting  NASDAQ100_INDEX        5    quintile  pre_2020 7284        1.614089              1.609466    -0.004623              0.002873
hist_gradient_boosting  NASDAQ100_INDEX       20      binary 2020_2021  505        0.680094              0.627585    -0.052509              0.083668
hist_gradient_boosting  NASDAQ100_INDEX       20      binary 2022_2023  502        0.695401              0.689297    -0.006103              0.008855
hist_gradient_boosting  NASDAQ100_INDEX       20      binary 2024_plus  712        0.676313              0.650640    -0.025673              0.039458
hist_gradient_boosting  NASDAQ100_INDEX       20      binary  pre_2020 7284        0.741264              0.666950    -0.074314              0.111423
hist_gradient_boosting  NASDAQ100_INDEX       20    quintile 2020_2021  505        1.651520              1.609381    -0.042139              0.026184
hist_gradient_boosting  NASDAQ100_INDEX       20    quintile 2022_2023  502        1.638981              1.609417    -0.029564              0.018369
hist_gradient_boosting  NASDAQ100_INDEX       20    quintile 2024_plus  712        1.703553              1.609465    -0.094087              0.058459
hist_gradient_boosting  NASDAQ100_INDEX       20    quintile  pre_2020 7284        1.772766              1.609460    -0.163306              0.101466
hist_gradient_boosting             RGBI        5      binary 2020_2021  505        0.699899              0.703754     0.003855             -0.005478
hist_gradient_boosting             RGBI        5      binary 2022_2023  491        0.692926              0.701411     0.008485             -0.012097
hist_gradient_boosting             RGBI        5      binary 2024_plus  583        0.702422              0.699896    -0.002526              0.003610
hist_gradient_boosting             RGBI        5      binary  pre_2020 3328        0.705104              0.693315    -0.011788              0.017003
hist_gradient_boosting             RGBI        5    quintile 2020_2021  505        1.551032              1.609337     0.058305             -0.036229
hist_gradient_boosting             RGBI        5    quintile 2022_2023  491        1.501638              1.609373     0.107735             -0.066942
hist_gradient_boosting             RGBI        5    quintile 2024_plus  583        1.514204              1.609238     0.095034             -0.059055
hist_gradient_boosting             RGBI        5    quintile  pre_2020 3328        1.608577              1.609612     0.001035             -0.000643
hist_gradient_boosting             RGBI       20      binary 2020_2021  505        0.760357              0.752691    -0.007666              0.010184
hist_gradient_boosting             RGBI       20      binary 2022_2023  491        0.727844              0.709023    -0.018821              0.026545
hist_gradient_boosting             RGBI       20      binary 2024_plus  568        0.698755              0.703298     0.004543             -0.006459
hist_gradient_boosting             RGBI       20      binary  pre_2020 2909        0.719351              0.690825    -0.028526              0.041293
hist_gradient_boosting             RGBI       20    quintile 2020_2021  505        1.563171              1.609354     0.046184             -0.028697
hist_gradient_boosting             RGBI       20    quintile 2022_2023  491        1.759367              1.609367    -0.150000              0.093204
hist_gradient_boosting             RGBI       20    quintile 2024_plus  568        1.619662              1.609231    -0.010431              0.006482
hist_gradient_boosting             RGBI       20    quintile  pre_2020 2909        1.692478              1.609573    -0.082905              0.051507
hist_gradient_boosting      SP500_INDEX        5      binary 2020_2021  487        0.669570              0.662824    -0.006746              0.010178
hist_gradient_boosting      SP500_INDEX        5      binary 2022_2023  483        0.696697              0.695820    -0.000878              0.001261
hist_gradient_boosting      SP500_INDEX        5      binary 2024_plus  698        0.688169              0.676538    -0.011631              0.017192
hist_gradient_boosting      SP500_INDEX        5      binary  pre_2020 6542        0.705660              0.684036    -0.021624              0.031613
hist_gradient_boosting      SP500_INDEX        5    quintile 2020_2021  487        1.547948              1.609385     0.061438             -0.038175
hist_gradient_boosting      SP500_INDEX        5    quintile 2022_2023  483        1.578150              1.609397     0.031246             -0.019415
hist_gradient_boosting      SP500_INDEX        5    quintile 2024_plus  698        1.597139              1.609451     0.012313             -0.007650
hist_gradient_boosting      SP500_INDEX        5    quintile  pre_2020 6542        1.611832              1.609453    -0.002379              0.001478
hist_gradient_boosting      SP500_INDEX       20      binary 2020_2021  487        0.683991              0.594005    -0.089985              0.151489
hist_gradient_boosting      SP500_INDEX       20      binary 2022_2023  483        0.672952              0.711057     0.038106             -0.053590
hist_gradient_boosting      SP500_INDEX       20      binary 2024_plus  683        0.678457              0.626732    -0.051725              0.082532
hist_gradient_boosting      SP500_INDEX       20      binary  pre_2020 6559        0.740299              0.666028    -0.074271              0.111513
hist_gradient_boosting      SP500_INDEX       20    quintile 2020_2021  487        1.610056              1.609413    -0.000643              0.000399
hist_gradient_boosting      SP500_INDEX       20    quintile 2022_2023  483        1.554947              1.609383     0.054436             -0.033824
hist_gradient_boosting      SP500_INDEX       20    quintile 2024_plus  683        1.657103              1.609455    -0.047648              0.029605
hist_gradient_boosting      SP500_INDEX       20    quintile  pre_2020 6559        1.764961              1.609464    -0.155497              0.096614

## Fixed 124-test inference family

                                                   hypothesis_id               family                  model    instrument_id  horizon target_type    n  mean_effect   hac_se    t_stat  p_value      status   p_holm  significant_holm_05
                       decision_tree|IMOEX|H5|binary|climatology model_vs_climatology          decision_tree            IMOEX        5      binary 2254    -0.003589 0.004080 -0.879578 0.810409          OK 1.000000                False
                     decision_tree|IMOEX|H5|quintile|climatology model_vs_climatology          decision_tree            IMOEX        5    quintile 2254     0.017878 0.015037  1.188929 0.117296          OK 1.000000                False
                      decision_tree|IMOEX|H20|binary|climatology model_vs_climatology          decision_tree            IMOEX       20      binary 2104    -0.008453 0.006350 -1.331059 0.908343          OK 1.000000                False
                    decision_tree|IMOEX|H20|quintile|climatology model_vs_climatology          decision_tree            IMOEX       20    quintile 2104     0.036937 0.015042  2.455513 0.007074          OK 0.863074                False
                decision_tree|BTCUSDT_SPOT|H5|binary|climatology model_vs_climatology          decision_tree     BTCUSDT_SPOT        5      binary 4198    -0.044300 0.008375 -5.289663 1.000000          OK 1.000000                False
              decision_tree|BTCUSDT_SPOT|H5|quintile|climatology model_vs_climatology          decision_tree     BTCUSDT_SPOT        5    quintile 4198    -0.172163 0.049365 -3.487526 0.999754          OK 1.000000                False
               decision_tree|BTCUSDT_SPOT|H20|binary|climatology model_vs_climatology          decision_tree     BTCUSDT_SPOT       20      binary 4153    -0.779419 0.223897 -3.481157 0.999748          OK 1.000000                False
             decision_tree|BTCUSDT_SPOT|H20|quintile|climatology model_vs_climatology          decision_tree     BTCUSDT_SPOT       20    quintile 4153    -1.018580 0.228453 -4.458590 0.999996          OK 1.000000                False
                decision_tree|ETHUSDT_SPOT|H5|binary|climatology model_vs_climatology          decision_tree     ETHUSDT_SPOT        5      binary 3041    -0.045941 0.008953 -5.131206 1.000000          OK 1.000000                False
              decision_tree|ETHUSDT_SPOT|H5|quintile|climatology model_vs_climatology          decision_tree     ETHUSDT_SPOT        5    quintile 3041    -0.361474 0.084647 -4.270354 0.999990          OK 1.000000                False
               decision_tree|ETHUSDT_SPOT|H20|binary|climatology model_vs_climatology          decision_tree     ETHUSDT_SPOT       20      binary 2995    -0.353982 0.147182 -2.405067 0.991885          OK 1.000000                False
             decision_tree|ETHUSDT_SPOT|H20|quintile|climatology model_vs_climatology          decision_tree     ETHUSDT_SPOT       20    quintile 2995    -1.045636 0.238437 -4.385367 0.999994          OK 1.000000                False
             decision_tree|NASDAQ100_INDEX|H5|binary|climatology model_vs_climatology          decision_tree  NASDAQ100_INDEX        5      binary 9018    -0.029244 0.004242 -6.894255 1.000000          OK 1.000000                False
           decision_tree|NASDAQ100_INDEX|H5|quintile|climatology model_vs_climatology          decision_tree  NASDAQ100_INDEX        5    quintile 9018    -0.021903 0.015222 -1.438875 0.924890          OK 1.000000                False
            decision_tree|NASDAQ100_INDEX|H20|binary|climatology model_vs_climatology          decision_tree  NASDAQ100_INDEX       20      binary 9003    -0.164730 0.053404 -3.084599 0.998978          OK 1.000000                False
          decision_tree|NASDAQ100_INDEX|H20|quintile|climatology model_vs_climatology          decision_tree  NASDAQ100_INDEX       20    quintile 9003    -0.325935 0.081879 -3.980687 0.999965          OK 1.000000                False
                 decision_tree|SP500_INDEX|H5|binary|climatology model_vs_climatology          decision_tree      SP500_INDEX        5      binary 8210    -0.021129 0.004210 -5.019159 1.000000          OK 1.000000                False
               decision_tree|SP500_INDEX|H5|quintile|climatology model_vs_climatology          decision_tree      SP500_INDEX        5    quintile 8210     0.021918 0.006540  3.351164 0.000404          OK 0.050118                False
                decision_tree|SP500_INDEX|H20|binary|climatology model_vs_climatology          decision_tree      SP500_INDEX       20      binary 8212    -0.272943 0.078680 -3.469024 0.999737          OK 1.000000                False
              decision_tree|SP500_INDEX|H20|quintile|climatology model_vs_climatology          decision_tree      SP500_INDEX       20    quintile 8212    -0.198748 0.064294 -3.091260 0.999000          OK 1.000000                False
            decision_tree|COPPER_FUT_YAHOO|H5|binary|climatology model_vs_climatology          decision_tree COPPER_FUT_YAHOO        5      binary 2561    -0.011122 0.002578 -4.314032 0.999992          OK 1.000000                False
          decision_tree|COPPER_FUT_YAHOO|H5|quintile|climatology model_vs_climatology          decision_tree COPPER_FUT_YAHOO        5    quintile 2561    -0.010156 0.003985 -2.548635 0.994564          OK 1.000000                False
           decision_tree|COPPER_FUT_YAHOO|H20|binary|climatology model_vs_climatology          decision_tree COPPER_FUT_YAHOO       20      binary 2450    -0.003000 0.005575 -0.538089 0.704718          OK 1.000000                False
         decision_tree|COPPER_FUT_YAHOO|H20|quintile|climatology model_vs_climatology          decision_tree COPPER_FUT_YAHOO       20    quintile 2450    -0.099224 0.064386 -1.541076 0.938286          OK 1.000000                False
             decision_tree|BRENT_FUT_YAHOO|H5|binary|climatology model_vs_climatology          decision_tree  BRENT_FUT_YAHOO        5      binary 2507    -0.007627 0.003343 -2.281567 0.988701          OK 1.000000                False
           decision_tree|BRENT_FUT_YAHOO|H5|quintile|climatology model_vs_climatology          decision_tree  BRENT_FUT_YAHOO        5    quintile 2507    -0.005334 0.006723 -0.793350 0.786175          OK 1.000000                False
            decision_tree|BRENT_FUT_YAHOO|H20|binary|climatology model_vs_climatology          decision_tree  BRENT_FUT_YAHOO       20      binary 2472    -0.019823 0.009689 -2.045854 0.979562          OK 1.000000                False
          decision_tree|BRENT_FUT_YAHOO|H20|quintile|climatology model_vs_climatology          decision_tree  BRENT_FUT_YAHOO       20    quintile 2472    -0.078933 0.024753 -3.188798 0.999277          OK 1.000000                False
              decision_tree|GOLD_FUT_YAHOO|H5|binary|climatology model_vs_climatology          decision_tree   GOLD_FUT_YAHOO        5      binary 3207    -0.062667 0.009874 -6.346523 1.000000          OK 1.000000                False
            decision_tree|GOLD_FUT_YAHOO|H5|quintile|climatology model_vs_climatology          decision_tree   GOLD_FUT_YAHOO        5    quintile 3207    -0.076128 0.017440 -4.365068 0.999993          OK 1.000000                False
             decision_tree|GOLD_FUT_YAHOO|H20|binary|climatology model_vs_climatology          decision_tree   GOLD_FUT_YAHOO       20      binary 3114    -0.101764 0.030738 -3.310643 0.999529          OK 1.000000                False
           decision_tree|GOLD_FUT_YAHOO|H20|quintile|climatology model_vs_climatology          decision_tree   GOLD_FUT_YAHOO       20    quintile 3114    -0.729522 0.214018 -3.408690 0.999669          OK 1.000000                False
                        decision_tree|RGBI|H5|binary|climatology model_vs_climatology          decision_tree             RGBI        5      binary 4907    -0.008277 0.004230 -1.956613 0.974775          OK 1.000000                False
                      decision_tree|RGBI|H5|quintile|climatology model_vs_climatology          decision_tree             RGBI        5    quintile 4907     0.010156 0.015626  0.649958 0.257875          OK 1.000000                False
                       decision_tree|RGBI|H20|binary|climatology model_vs_climatology          decision_tree             RGBI       20      binary 4473    -0.025192 0.011687 -2.155509 0.984412          OK 1.000000                False
                     decision_tree|RGBI|H20|quintile|climatology model_vs_climatology          decision_tree             RGBI       20    quintile 4473    -0.507621 0.194994 -2.603270 0.995368          OK 1.000000                False
                  decision_tree|CNYRUB_TOM|H5|binary|climatology model_vs_climatology          decision_tree       CNYRUB_TOM        5      binary 1073    -0.027107 0.010610 -2.554785 0.994619          OK 1.000000                False
                decision_tree|CNYRUB_TOM|H5|quintile|climatology model_vs_climatology          decision_tree       CNYRUB_TOM        5    quintile 1073    -0.048549 0.045938 -1.056827 0.854586          OK 1.000000                False
                 decision_tree|CNYRUB_TOM|H20|binary|climatology model_vs_climatology          decision_tree       CNYRUB_TOM       20      binary 1025    -0.064454 0.035439 -1.818722 0.965377          OK 1.000000                False
               decision_tree|CNYRUB_TOM|H20|quintile|climatology model_vs_climatology          decision_tree       CNYRUB_TOM       20    quintile 1025    -0.750701 0.363217 -2.066811 0.980499          OK 1.000000                False
              hist_gradient_boosting|IMOEX|H5|binary|climatology model_vs_climatology hist_gradient_boosting            IMOEX        5      binary 2254    -0.003929 0.004386 -0.895706 0.814747          OK 1.000000                False
            hist_gradient_boosting|IMOEX|H5|quintile|climatology model_vs_climatology hist_gradient_boosting            IMOEX        5    quintile 2254     0.013307 0.012026  1.106520 0.134310          OK 1.000000                False
             hist_gradient_boosting|IMOEX|H20|binary|climatology model_vs_climatology hist_gradient_boosting            IMOEX       20      binary 2104    -0.010857 0.006931 -1.566378 0.941295          OK 1.000000                False
           hist_gradient_boosting|IMOEX|H20|quintile|climatology model_vs_climatology hist_gradient_boosting            IMOEX       20    quintile 2104     0.042353 0.021910  1.933049 0.026682          OK 1.000000                False
       hist_gradient_boosting|BTCUSDT_SPOT|H5|binary|climatology model_vs_climatology hist_gradient_boosting     BTCUSDT_SPOT        5      binary 4198    -0.027876 0.007233 -3.854220 0.999941          OK 1.000000                False
     hist_gradient_boosting|BTCUSDT_SPOT|H5|quintile|climatology model_vs_climatology hist_gradient_boosting     BTCUSDT_SPOT        5    quintile 4198    -0.085308 0.015313 -5.570947 1.000000          OK 1.000000                False
      hist_gradient_boosting|BTCUSDT_SPOT|H20|binary|climatology model_vs_climatology hist_gradient_boosting     BTCUSDT_SPOT       20      binary 4153    -0.105108 0.029706 -3.538332 0.999796          OK 1.000000                False
    hist_gradient_boosting|BTCUSDT_SPOT|H20|quintile|climatology model_vs_climatology hist_gradient_boosting     BTCUSDT_SPOT       20    quintile 4153    -0.240945 0.045252 -5.324514 1.000000          OK 1.000000                False
       hist_gradient_boosting|ETHUSDT_SPOT|H5|binary|climatology model_vs_climatology hist_gradient_boosting     ETHUSDT_SPOT        5      binary 3041    -0.046126 0.008867 -5.202122 1.000000          OK 1.000000                False
     hist_gradient_boosting|ETHUSDT_SPOT|H5|quintile|climatology model_vs_climatology hist_gradient_boosting     ETHUSDT_SPOT        5    quintile 3041    -0.101098 0.017087 -5.916661 1.000000          OK 1.000000                False
      hist_gradient_boosting|ETHUSDT_SPOT|H20|binary|climatology model_vs_climatology hist_gradient_boosting     ETHUSDT_SPOT       20      binary 2995    -0.164676 0.034085 -4.831377 0.999999          OK 1.000000                False
    hist_gradient_boosting|ETHUSDT_SPOT|H20|quintile|climatology model_vs_climatology hist_gradient_boosting     ETHUSDT_SPOT       20    quintile 2995    -0.377188 0.057159 -6.598981 1.000000          OK 1.000000                False
    hist_gradient_boosting|NASDAQ100_INDEX|H5|binary|climatology model_vs_climatology hist_gradient_boosting  NASDAQ100_INDEX        5      binary 9018    -0.029368 0.003975 -7.387515 1.000000          OK 1.000000                False
  hist_gradient_boosting|NASDAQ100_INDEX|H5|quintile|climatology model_vs_climatology hist_gradient_boosting  NASDAQ100_INDEX        5    quintile 9018    -0.006512 0.007768 -0.838267 0.799048          OK 1.000000                False
   hist_gradient_boosting|NASDAQ100_INDEX|H20|binary|climatology model_vs_climatology hist_gradient_boosting  NASDAQ100_INDEX       20      binary 9003    -0.065440 0.012246 -5.343645 1.000000          OK 1.000000                False
 hist_gradient_boosting|NASDAQ100_INDEX|H20|quintile|climatology model_vs_climatology hist_gradient_boosting  NASDAQ100_INDEX       20    quintile 9003    -0.143578 0.022406 -6.407904 1.000000          OK 1.000000                False
        hist_gradient_boosting|SP500_INDEX|H5|binary|climatology model_vs_climatology hist_gradient_boosting      SP500_INDEX        5      binary 8210    -0.018672 0.004029 -4.633895 0.999998          OK 1.000000                False
      hist_gradient_boosting|SP500_INDEX|H5|quintile|climatology model_vs_climatology hist_gradient_boosting      SP500_INDEX        5    quintile 8210     0.004634 0.007821  0.592466 0.276778          OK 1.000000                False
       hist_gradient_boosting|SP500_INDEX|H20|binary|climatology model_vs_climatology hist_gradient_boosting      SP500_INDEX       20      binary 8212    -0.066718 0.013347 -4.998603 1.000000          OK 1.000000                False
     hist_gradient_boosting|SP500_INDEX|H20|quintile|climatology model_vs_climatology hist_gradient_boosting      SP500_INDEX       20    quintile 8212    -0.124996 0.023580 -5.301000 1.000000          OK 1.000000                False
   hist_gradient_boosting|COPPER_FUT_YAHOO|H5|binary|climatology model_vs_climatology hist_gradient_boosting COPPER_FUT_YAHOO        5      binary 2561    -0.008767 0.002319 -3.779675 0.999920          OK 1.000000                False
 hist_gradient_boosting|COPPER_FUT_YAHOO|H5|quintile|climatology model_vs_climatology hist_gradient_boosting COPPER_FUT_YAHOO        5    quintile 2561    -0.022603 0.004670 -4.839737 0.999999          OK 1.000000                False
  hist_gradient_boosting|COPPER_FUT_YAHOO|H20|binary|climatology model_vs_climatology hist_gradient_boosting COPPER_FUT_YAHOO       20      binary 2450    -0.005881 0.005075 -1.158827 0.876680          OK 1.000000                False
hist_gradient_boosting|COPPER_FUT_YAHOO|H20|quintile|climatology model_vs_climatology hist_gradient_boosting COPPER_FUT_YAHOO       20    quintile 2450    -0.053967 0.010087 -5.350171 1.000000          OK 1.000000                False
    hist_gradient_boosting|BRENT_FUT_YAHOO|H5|binary|climatology model_vs_climatology hist_gradient_boosting  BRENT_FUT_YAHOO        5      binary 2507    -0.005032 0.003308 -1.521149 0.935826          OK 1.000000                False
  hist_gradient_boosting|BRENT_FUT_YAHOO|H5|quintile|climatology model_vs_climatology hist_gradient_boosting  BRENT_FUT_YAHOO        5    quintile 2507    -0.008265 0.008266 -0.999899 0.841272          OK 1.000000                False
   hist_gradient_boosting|BRENT_FUT_YAHOO|H20|binary|climatology model_vs_climatology hist_gradient_boosting  BRENT_FUT_YAHOO       20      binary 2472    -0.017003 0.008878 -1.915115 0.972203          OK 1.000000                False
 hist_gradient_boosting|BRENT_FUT_YAHOO|H20|quintile|climatology model_vs_climatology hist_gradient_boosting  BRENT_FUT_YAHOO       20    quintile 2472    -0.085525 0.016581 -5.158145 1.000000          OK 1.000000                False
     hist_gradient_boosting|GOLD_FUT_YAHOO|H5|binary|climatology model_vs_climatology hist_gradient_boosting   GOLD_FUT_YAHOO        5      binary 3207    -0.042764 0.008098 -5.281012 1.000000          OK 1.000000                False
   hist_gradient_boosting|GOLD_FUT_YAHOO|H5|quintile|climatology model_vs_climatology hist_gradient_boosting   GOLD_FUT_YAHOO        5    quintile 3207    -0.104262 0.014159 -7.363649 1.000000          OK 1.000000                False
    hist_gradient_boosting|GOLD_FUT_YAHOO|H20|binary|climatology model_vs_climatology hist_gradient_boosting   GOLD_FUT_YAHOO       20      binary 3114    -0.101859 0.022447 -4.537855 0.999997          OK 1.000000                False
  hist_gradient_boosting|GOLD_FUT_YAHOO|H20|quintile|climatology model_vs_climatology hist_gradient_boosting   GOLD_FUT_YAHOO       20    quintile 3114    -0.249468 0.037432 -6.664548 1.000000          OK 1.000000                False
               hist_gradient_boosting|RGBI|H5|binary|climatology model_vs_climatology hist_gradient_boosting             RGBI        5      binary 4907    -0.007049 0.003855 -1.828711 0.966248          OK 1.000000                False
             hist_gradient_boosting|RGBI|H5|quintile|climatology model_vs_climatology hist_gradient_boosting             RGBI        5    quintile 4907     0.028773 0.009928  2.898314 0.001884          OK 0.231755                False
              hist_gradient_boosting|RGBI|H20|binary|climatology model_vs_climatology hist_gradient_boosting             RGBI       20      binary 4473    -0.020907 0.009848 -2.122923 0.983092          OK 1.000000                False
            hist_gradient_boosting|RGBI|H20|quintile|climatology model_vs_climatology hist_gradient_boosting             RGBI       20    quintile 4473    -0.066493 0.024870 -2.673651 0.996235          OK 1.000000                False
         hist_gradient_boosting|CNYRUB_TOM|H5|binary|climatology model_vs_climatology hist_gradient_boosting       CNYRUB_TOM        5      binary 1073    -0.031542 0.010391 -3.035497 0.998770          OK 1.000000                False
       hist_gradient_boosting|CNYRUB_TOM|H5|quintile|climatology model_vs_climatology hist_gradient_boosting       CNYRUB_TOM        5    quintile 1073    -0.054592 0.021283 -2.565099 0.994775          OK 1.000000                False
        hist_gradient_boosting|CNYRUB_TOM|H20|binary|climatology model_vs_climatology hist_gradient_boosting       CNYRUB_TOM       20      binary 1025    -0.102350 0.038342 -2.669398 0.996141          OK 1.000000                False
      hist_gradient_boosting|CNYRUB_TOM|H20|quintile|climatology model_vs_climatology hist_gradient_boosting       CNYRUB_TOM       20    quintile 1025    -0.165091 0.062765 -2.630300 0.995671          OK 1.000000                False
                          decision_tree|IMOEX|H5|binary|matching    model_vs_matching          decision_tree            IMOEX        5      binary 1976     0.009254 0.005028  1.840350 0.032933          OK 1.000000                False
                         decision_tree|IMOEX|H20|binary|matching    model_vs_matching          decision_tree            IMOEX       20      binary 1967     0.019137 0.009804  1.951920 0.025545          OK 1.000000                False
                   decision_tree|BTCUSDT_SPOT|H5|binary|matching    model_vs_matching          decision_tree     BTCUSDT_SPOT        5      binary 3041    -0.021186 0.009045 -2.342189 0.990382          OK 1.000000                False
                  decision_tree|BTCUSDT_SPOT|H20|binary|matching    model_vs_matching          decision_tree     BTCUSDT_SPOT       20      binary 2995    -0.836666 0.294934 -2.836793 0.997706          OK 1.000000                False
                   decision_tree|ETHUSDT_SPOT|H5|binary|matching    model_vs_matching          decision_tree     ETHUSDT_SPOT        5      binary 2980    -0.021315 0.009271 -2.299158 0.989218          OK 1.000000                False
                  decision_tree|ETHUSDT_SPOT|H20|binary|matching    model_vs_matching          decision_tree     ETHUSDT_SPOT       20      binary 2934    -0.291575 0.145949 -1.997786 0.977084          OK 1.000000                False
                decision_tree|NASDAQ100_INDEX|H5|binary|matching    model_vs_matching          decision_tree  NASDAQ100_INDEX        5      binary 8957    -0.015259 0.004487 -3.400386 0.999662          OK 1.000000                False
               decision_tree|NASDAQ100_INDEX|H20|binary|matching    model_vs_matching          decision_tree  NASDAQ100_INDEX       20      binary 8942    -0.144617 0.053803 -2.687918 0.996398          OK 1.000000                False
                    decision_tree|SP500_INDEX|H5|binary|matching    model_vs_matching          decision_tree      SP500_INDEX        5      binary 8171    -0.010592 0.004116 -2.573618 0.994959          OK 1.000000                False
                   decision_tree|SP500_INDEX|H20|binary|matching    model_vs_matching          decision_tree      SP500_INDEX       20      binary 8153    -0.258077 0.079115 -3.262036 0.999445          OK 1.000000                False
               decision_tree|COPPER_FUT_YAHOO|H5|binary|matching    model_vs_matching          decision_tree COPPER_FUT_YAHOO        5      binary 2334     0.003410 0.005547  0.614745 0.269392          OK 1.000000                False
              decision_tree|COPPER_FUT_YAHOO|H20|binary|matching    model_vs_matching          decision_tree COPPER_FUT_YAHOO       20      binary 2232     0.013503 0.008173  1.652168 0.049320          OK 1.000000                False
                decision_tree|BRENT_FUT_YAHOO|H5|binary|matching    model_vs_matching          decision_tree  BRENT_FUT_YAHOO        5      binary 2168     0.008567 0.006362  1.346486 0.089143          OK 1.000000                False
               decision_tree|BRENT_FUT_YAHOO|H20|binary|matching    model_vs_matching          decision_tree  BRENT_FUT_YAHOO       20      binary 2219     0.024428 0.016653  1.466871 0.071276          OK 1.000000                False
                 decision_tree|GOLD_FUT_YAHOO|H5|binary|matching    model_vs_matching          decision_tree   GOLD_FUT_YAHOO        5      binary 3108    -0.041164 0.008790 -4.682919 0.999999          OK 1.000000                False
                decision_tree|GOLD_FUT_YAHOO|H20|binary|matching    model_vs_matching          decision_tree   GOLD_FUT_YAHOO       20      binary 3025    -0.058415 0.031215 -1.871395 0.969307          OK 1.000000                False
                           decision_tree|RGBI|H5|binary|matching    model_vs_matching          decision_tree             RGBI        5      binary 2965     0.000835 0.007443  0.112163 0.455351          OK 1.000000                False
                          decision_tree|RGBI|H20|binary|matching    model_vs_matching          decision_tree             RGBI       20      binary 2950    -0.013700 0.021902 -0.625502 0.734155          OK 1.000000                False
                     decision_tree|CNYRUB_TOM|H5|binary|matching    model_vs_matching          decision_tree       CNYRUB_TOM        5      binary 1073    -0.013066 0.009354 -1.396954 0.918642          OK 1.000000                False
                    decision_tree|CNYRUB_TOM|H20|binary|matching    model_vs_matching          decision_tree       CNYRUB_TOM       20      binary 1025    -0.049261 0.032257 -1.527171 0.936486          OK 1.000000                False
                 hist_gradient_boosting|IMOEX|H5|binary|matching    model_vs_matching hist_gradient_boosting            IMOEX        5      binary 1976     0.010349 0.004694  2.204934 0.013787          OK 1.000000                False
                hist_gradient_boosting|IMOEX|H20|binary|matching    model_vs_matching hist_gradient_boosting            IMOEX       20      binary 1967     0.020915 0.010226  2.045410 0.020474          OK 1.000000                False
          hist_gradient_boosting|BTCUSDT_SPOT|H5|binary|matching    model_vs_matching hist_gradient_boosting     BTCUSDT_SPOT        5      binary 3041     0.001890 0.006860  0.275503 0.391474          OK 1.000000                False
         hist_gradient_boosting|BTCUSDT_SPOT|H20|binary|matching    model_vs_matching hist_gradient_boosting     BTCUSDT_SPOT       20      binary 2995    -0.036433 0.028775 -1.266140 0.897219          OK 1.000000                False
          hist_gradient_boosting|ETHUSDT_SPOT|H5|binary|matching    model_vs_matching hist_gradient_boosting     ETHUSDT_SPOT        5      binary 2980    -0.020421 0.008603 -2.373681 0.991163          OK 1.000000                False
         hist_gradient_boosting|ETHUSDT_SPOT|H20|binary|matching    model_vs_matching hist_gradient_boosting     ETHUSDT_SPOT       20      binary 2934    -0.095724 0.025745 -3.718121 0.999898          OK 1.000000                False
       hist_gradient_boosting|NASDAQ100_INDEX|H5|binary|matching    model_vs_matching hist_gradient_boosting  NASDAQ100_INDEX        5      binary 8957    -0.015814 0.003893 -4.062169 0.999975          OK 1.000000                False
      hist_gradient_boosting|NASDAQ100_INDEX|H20|binary|matching    model_vs_matching hist_gradient_boosting  NASDAQ100_INDEX       20      binary 8942    -0.044928 0.011481 -3.913270 0.999954          OK 1.000000                False
           hist_gradient_boosting|SP500_INDEX|H5|binary|matching    model_vs_matching hist_gradient_boosting      SP500_INDEX        5      binary 8171    -0.008189 0.003713 -2.205708 0.986284          OK 1.000000                False
          hist_gradient_boosting|SP500_INDEX|H20|binary|matching    model_vs_matching hist_gradient_boosting      SP500_INDEX       20      binary 8153    -0.050511 0.012843 -3.932989 0.999958          OK 1.000000                False
      hist_gradient_boosting|COPPER_FUT_YAHOO|H5|binary|matching    model_vs_matching hist_gradient_boosting COPPER_FUT_YAHOO        5      binary 2334     0.005182 0.005614  0.922981 0.178056          OK 1.000000                False
     hist_gradient_boosting|COPPER_FUT_YAHOO|H20|binary|matching    model_vs_matching hist_gradient_boosting COPPER_FUT_YAHOO       20      binary 2232     0.011316 0.008039  1.407674 0.079684          OK 1.000000                False
       hist_gradient_boosting|BRENT_FUT_YAHOO|H5|binary|matching    model_vs_matching hist_gradient_boosting  BRENT_FUT_YAHOO        5      binary 2168     0.011934 0.006268  1.903785 0.028535          OK 1.000000                False
      hist_gradient_boosting|BRENT_FUT_YAHOO|H20|binary|matching    model_vs_matching hist_gradient_boosting  BRENT_FUT_YAHOO       20      binary 2219     0.027485 0.016295  1.686699 0.045901          OK 1.000000                False
        hist_gradient_boosting|GOLD_FUT_YAHOO|H5|binary|matching    model_vs_matching hist_gradient_boosting   GOLD_FUT_YAHOO        5      binary 3108    -0.020718 0.006623 -3.128045 0.999112          OK 1.000000                False
       hist_gradient_boosting|GOLD_FUT_YAHOO|H20|binary|matching    model_vs_matching hist_gradient_boosting   GOLD_FUT_YAHOO       20      binary 3025    -0.056719 0.018946 -2.993674 0.998611          OK 1.000000                False
                  hist_gradient_boosting|RGBI|H5|binary|matching    model_vs_matching hist_gradient_boosting             RGBI        5      binary 2965     0.001278 0.006480  0.197224 0.421833          OK 1.000000                False
                 hist_gradient_boosting|RGBI|H20|binary|matching    model_vs_matching hist_gradient_boosting             RGBI       20      binary 2950    -0.003155 0.019258 -0.163840 0.565066          OK 1.000000                False
            hist_gradient_boosting|CNYRUB_TOM|H5|binary|matching    model_vs_matching hist_gradient_boosting       CNYRUB_TOM        5      binary 1073    -0.017502 0.009543 -1.834065 0.966539          OK 1.000000                False
           hist_gradient_boosting|CNYRUB_TOM|H20|binary|matching    model_vs_matching hist_gradient_boosting       CNYRUB_TOM       20      binary 1025    -0.087157 0.037987 -2.294384 0.989015          OK 1.000000                False
                                    decision_tree|H5|random_top5 model_vs_random_top5          decision_tree    CROSS_SECTION        5    quintile  271     0.001027 0.001256  0.817732 0.207116          OK 1.000000                False
                                   decision_tree|H20|random_top5 model_vs_random_top5          decision_tree    CROSS_SECTION       20    quintile    0          NaN      NaN       NaN 1.000000 UNAVAILABLE 1.000000                False
                           hist_gradient_boosting|H5|random_top5 model_vs_random_top5 hist_gradient_boosting    CROSS_SECTION        5    quintile  271     0.000840 0.001372  0.611858 0.270573          OK 1.000000                False
                          hist_gradient_boosting|H20|random_top5 model_vs_random_top5 hist_gradient_boosting    CROSS_SECTION       20    quintile    0          NaN      NaN       NaN 1.000000 UNAVAILABLE 1.000000                False

## Fold status

model                   fold_status                            
decision_tree           COMPLETE_CASE_COVERAGE_BELOW_80_PERCENT    1594
                        INSUFFICIENT_TRAIN_HISTORY                  560
                        NO_COMPLETE_OOS_ROWS                        150
                        NO_FEATURE_PASSES_80_PERCENT                478
                        OK                                         7570
hist_gradient_boosting  COMPLETE_CASE_COVERAGE_BELOW_80_PERCENT    1594
                        INSUFFICIENT_TRAIN_HISTORY                  560
                        NO_COMPLETE_OOS_ROWS                        150
                        NO_FEATURE_PASSES_80_PERCENT                478
                        OK                                         7570

## Interpretation boundary

HAC/Newey-West tests use paired OOS loss differences and Bartlett weights with lag H-1. Holm is applied to the complete fixed family of 124 hypotheses; unavailable comparisons retain p=1. Random TOP-5 compares model-ranked five-instrument mean realized return with the same-date full-universe mean, the expected return of a uniformly random five-instrument subset. It is not a strategy or PnL simulation.
Temporal robustness uses four predefined periods. Post-2024 degradation is assessed separately and is required for local survival. No Selector promotion is automatic.
