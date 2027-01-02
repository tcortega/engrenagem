package elocindev.tierify;

import draylar.tiered.api.ModifierUtils;
import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.concurrent.ThreadLocalRandom;
import net.minecraft.class_1657;
import net.minecraft.class_1792;
import net.minecraft.class_2960;

/** Luck no sorteio de qualidade do Tierify. Quem chama e o ModifierUtils, alterado por tools/tierify.py. */
public final class Sorte {
    /**
     * O original faz peso * (1 - 0.05 * luck), que fica negativo acima de 20 e da erro acima de 26:
     * o item sai sem qualidade e sem gastar material. Aqui o peso para em 1.
     */
    public static int peso(int peso, float luck) {
        return Math.max(1, (int) (peso * (1F - Tierify.CONFIG.luckReforgeModifier * luck)));
    }

    /** O original ignora o luck na reforja. Mesma regra do craft: so perde peso quem passa de 1/3 do maior. */
    public static class_2960 reforja(List<String> qualidades, class_1792 item, class_1657 jogador) {
        LinkedHashSet<class_2960> unicos = new LinkedHashSet<>();
        for (String q : qualidades) unicos.addAll(ModifierUtils.getAttributeIDsForQuality(q, item));
        if (unicos.isEmpty()) return null;

        List<class_2960> ids = new ArrayList<>(unicos);
        int[] pesos = new int[ids.size()];
        int maior = 0;
        for (int i = 0; i < pesos.length; i++) {
            pesos[i] = Tierify.ATTRIBUTE_DATA_LOADER.getItemAttributes().get(ids.get(i)).getWeight() + 1;
            maior = Math.max(maior, pesos[i]);
        }
        int soma = 0;
        for (int i = 0; i < pesos.length; i++) {
            if (pesos[i] > maior / 3) pesos[i] = peso(pesos[i], jogador.method_7292());
            soma += pesos[i];
        }
        int sorteio = ThreadLocalRandom.current().nextInt(soma);
        for (int i = 0; i < pesos.length; i++) {
            sorteio -= pesos[i];
            if (sorteio < 0) return ids.get(i);
        }
        throw new AssertionError();
    }
}
