# Inject match data and a title into the comparison page template.
import sys
tpl, data, out, title = sys.argv[1:5]
open(out, "w").write(open(tpl).read().replace("__DATA__", open(data).read()).replace("__TITLE__", title))
