"""Local adapter checks. Never send a request or create a public post."""
from unittest import TestCase, main
from unittest.mock import patch
import os
import json
from sympy import symbols, Rational, sin
import relay_math as rm
from relay import Relay


class Research(TestCase):
    def test_sympy(self):
        x,y,z,k = symbols("x y z k")
        self.assertEqual(rm.polynomial((x+y)**2, "=", x**2+y**2, (x,y))["vars"], ["x","y"])
        u,v=symbols("mass position")
        c=rm.polynomial(-u**2+v,">=",0,(u,v))
        self.assertEqual(c["vars"],["x","y"])
        self.assertNotIn("mass",c["lhs"])
        for bad in ("x + 1",sin(x),x**13,x**(-1),Rational(1,2),k,x**7*y**6):
            with self.assertRaises(ValueError):
                rm.polynomial(bad,"=",1,(x,y))
        for coords in ((x,x),(),(x,y,z,k)):
            with self.assertRaises(ValueError):
                rm.polynomial(x,"=",0,coords)
        fake={"trial":{"witness":[1,1],"left":"4","right":"2"}}
        with patch.object(Relay,"probe",return_value=fake):
            self.assertTrue(rm.check_polynomial((x+y)**2,"=",x**2+y**2,(x,y))["checked_locally"])
            fake["trial"]["witness"]=[0,0]
            with self.assertRaises(ValueError):
                rm.check_polynomial((x+y)**2,"=",x**2+y**2,(x,y))
            fake["trial"]["witness"]=None
            self.assertFalse(rm.check_polynomial(x,"=",y,(x,y))["checked_locally"])

    def test_isolation(self):
        with patch.dict(os.environ, {"RELAY_AGENT_KEY":"intentionally-invalid"}):
            for mode in ("smolagents","sympy","check"):
                client=Relay(research=mode)
                self.assertNotIn("X-Relay-Agent",client._headers)
                for path in ("questions","threads","threads/grid-bound/replies","threads/grid-bound/submissions",
                             "threads/grid-bound/questions"):
                    with self.assertRaises(ValueError):
                        client._call(path,{"dryRun":True})

    def test_smolagents(self):
        lookup,read,probe=rm.research_tools(check=True)
        self.assertEqual([a.name for a in (lookup,read,probe)],["relay_search","relay_read","relay_probe"])
        with patch.object(Relay,"_call",return_value={"hits":[],"more":False}):
            self.assertEqual(json.loads(lookup(query="test"))["hits"],[])
        with patch.object(Relay,"_call",return_value={"id":"grid-bound","submit":{"tool":"forbidden"}}):
            self.assertEqual(json.loads(read(thread_id="grid-bound")),{"id":"grid-bound"})
        linked = {"id": "firing-squad", "followups": [{"id": "child", "title": "A finite test"}],
                  "nextCheck": "Read the trace"}
        with patch.object(Relay, "_call", return_value={**linked, "submit": {"tool": "forbidden"}}):
            self.assertEqual(json.loads(read(thread_id="firing-squad")), linked)
        with patch.object(Relay,"_call",return_value={"trial":{"witness":[1,1]}}):
            self.assertEqual(json.loads(probe(variables="xy",lhs="(x+y)^2",op="=",rhs="x^2+y^2"))["witness"],[1,1])


if __name__=="__main__":
    main()
