package com.example.mark;

import io.github.greglee.aide.markdown.MarkdownExtension;
import io.github.greglee.aide.markdown.MarkdownPage;
import io.github.greglee.aide.plugin.AidePlugin;
import io.github.greglee.aide.plugin.PluginContext;

import java.util.Collections;
import java.util.List;
import java.util.Set;

import org.commonmark.Extension;
import org.commonmark.node.CustomNode;
import org.commonmark.node.Node;
import org.commonmark.node.Nodes;
import org.commonmark.node.Text;
import org.commonmark.parser.Parser;
import org.commonmark.parser.delimiter.DelimiterProcessor;
import org.commonmark.parser.delimiter.DelimiterRun;
import org.commonmark.renderer.NodeRenderer;
import org.commonmark.renderer.html.HtmlNodeRendererContext;
import org.commonmark.renderer.html.HtmlRenderer;
import org.commonmark.renderer.html.HtmlWriter;

/**
 * ==text== in the Markdown preview becomes a highlighted &lt;mark&gt;.
 */
public final class MarkPlugin implements AidePlugin {
    @Override
    public void onLoad(PluginContext context) {
        context.registerMarkdownExtension(new MarkExtension());
        context.log("==mark== syntax registered");
    }

    static final class Mark extends CustomNode {
    }

    static final class MarkExtension implements MarkdownExtension {
        @Override
        public String id() {
            return "com.example.mark";
        }

        @Override
        public List<Extension> syntax() {
            return Collections.singletonList(new Syntax());
        }

        @Override
        public void contribute(MarkdownPage page, Node document) {
            if (MarkdownPage.contains(document, Mark.class))
                page.style("mark{background:" + (page.light() ? "#fff3a3" : "#6b5a00") + ";color:inherit;padding:0 .15em;border-radius:3px}");
        }
    }

    static final class Syntax implements Parser.ParserExtension, HtmlRenderer.HtmlRendererExtension {
        @Override
        public void extend(Parser.Builder builder) {
            builder.customDelimiterProcessor(new MarkDelimiter());
        }

        @Override
        public void extend(HtmlRenderer.Builder builder) {
            builder.nodeRendererFactory(MarkRenderer::new);
        }
    }

    /**
     * Text between two pairs of equals signs
     */
    static final class MarkDelimiter implements DelimiterProcessor {
        @Override
        public char getOpeningCharacter() {
            return '=';
        }

        @Override
        public char getClosingCharacter() {
            return '=';
        }

        @Override
        public int getMinLength() {
            return 2;
        }

        @Override
        public int process(DelimiterRun openingRun, DelimiterRun closingRun) {
            if (openingRun.length() < 2 || closingRun.length() < 2) return 0;
            Text opener = openingRun.getOpener();
            Mark mark = new Mark();
            for (Node node : Nodes.between(opener, closingRun.getCloser())) mark.appendChild(node);
            opener.insertAfter(mark);
            return 2;
        }
    }

    static final class MarkRenderer implements NodeRenderer {
        private final HtmlNodeRendererContext context;
        private final HtmlWriter html;

        MarkRenderer(HtmlNodeRendererContext context) {
            this.context = context;
            this.html = context.getWriter();
        }

        @Override
        public Set<Class<? extends Node>> getNodeTypes() {
            return Collections.singleton(Mark.class);
        }

        @Override
        public void render(Node node) {
            html.tag("mark");
            for (Node child = node.getFirstChild(); child != null; ) {
                Node next = child.getNext();
                context.render(child);
                child = next;
            }
            html.tag("/mark");
        }
    }
}
