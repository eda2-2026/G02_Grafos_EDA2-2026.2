"""Regras da rede de distribuição sobre a base de exemplo."""

import os
import tempfile
import unittest

from src.rede import RedeDistribuicao, Local


class TestRede(unittest.TestCase):
    def setUp(self):
        self.r = RedeDistribuicao.exemplo()

    def test_base_carregada(self):
        self.assertEqual(len(self.r.locais), 21)
        self.assertEqual(self.r.grafo.m, 27)
        self.assertEqual(self.r.cds(), ["CDG", "CDS"])

    def test_cobertura_do_cd_sia(self):
        alcancadas, fora = self.r.cobertura("CDS")
        self.assertEqual(fora, [])
        self.assertEqual(alcancadas["ASU"], 1)
        self.assertEqual(alcancadas["PLA"], 7)
        self.assertNotIn("CDS", alcancadas)
        self.assertNotIn("CDG", alcancadas)   # cobertura só lista lojas

    def test_rota_minima(self):
        c, p = self.r.rota("CDS", "SMA")
        self.assertEqual(c, ["CDS", "CDG", "GAM", "SMA"])
        self.assertEqual(p, 3)
        self.assertIsNone(self.r.rota("PLA", "CDS"))   # mão única: não volta

    def test_transferencia_escolhe_a_mais_proxima(self):
        dest, c = self.r.transferir_lote("TAG", ["ASU", "SMA", "PAR"])
        self.assertEqual(dest, "ASU")
        self.assertEqual(len(c) - 1, 4)
        self.assertIsNone(self.r.transferir_lote("BRZ", ["ASU"]))

    def test_recall(self):
        cd, c = self.r.devolucao_recall("SAM")
        self.assertEqual(cd, "CDS")
        self.assertEqual(c[0], "SAM")
        self.assertIsNone(self.r.devolucao_recall("BRZ"))
        self.assertEqual(self.r.lojas_sem_devolucao(), ["BRZ", "PLA", "SOB"])

    def test_lojas_sem_devolucao_bate_com_bfs_de_cada_loja(self):
        esperado = [l for l in self.r.lojas() if self.r.devolucao_recall(l) is None]
        self.assertEqual(self.r.lojas_sem_devolucao(), esperado)

    def test_nova_rota_resolve(self):
        self.r.adicionar_rota("BRZ", "CEI")
        self.assertIsNotNone(self.r.devolucao_recall("BRZ"))

    def test_cadastro_invalido(self):
        with self.assertRaises(ValueError):
            Local("X", "X", "deposito")
        with self.assertRaises(KeyError):
            self.r.adicionar_rota("CDS", "NAOEXISTE")
        with self.assertRaises(ValueError):
            self.r.adicionar_local(Local("CDS", "Outro", "cd"))

    def test_salvar_e_carregar(self):
        with tempfile.TemporaryDirectory() as d:
            arq = os.path.join(d, "rede.json")
            self.r.salvar(arq)
            r2 = RedeDistribuicao.carregar(arq)
        self.assertEqual(r2.rotas(), self.r.rotas())
        self.assertEqual(sorted(r2.locais), sorted(self.r.locais))


if __name__ == "__main__":
    unittest.main()
